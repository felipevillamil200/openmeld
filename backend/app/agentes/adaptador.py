"""Agente Adaptador: descarga el repositorio elegido y lo modifica según los requisitos.

Reglas de seguridad (el modelo propone, el código decide):
- Solo edita archivos de texto de `src/` e `index.html`; nunca package.json, lockfiles, configuración
  de compilación ni flujos de CI (ahí es donde un cambio malicioso se ejecutaría).
- Cada cambio es «buscar → reemplazar» sobre texto que existe; lo que no se encuentra se descarta.
- Se rechazan reemplazos que agreguen scripts, URLs, eval o acceso a cookies/almacenamiento.
- El .zip se extrae verificando que ninguna ruta salga de la carpeta de trabajo.
"""
import io
import re
import shutil
import zipfile
from pathlib import Path

from pydantic import BaseModel, Field

from .. import ia

EXTENSIONES = {".tsx", ".ts", ".jsx", ".js", ".css", ".html", ".json", ".vue", ".svelte"}
PROHIBIDO = ("<script", "eval(", "new Function", "document.cookie", "localStorage", "sessionStorage",
             "http://", "https://", "XMLHttpRequest", "child_process", "process.env")


class Cambio(BaseModel):
    archivo: str = Field(description="ruta relativa tal como aparece en la lista")
    buscar: str = Field(description="texto exacto que existe en el archivo (corto, único)")
    reemplazar: str
    motivo: str = Field(description="qué requisito cumple, en pocas palabras")


class Plan(BaseModel):
    resumen: str
    cambios: list[Cambio] = Field(description="máximo 25 cambios")


def extraer(zip_bytes: bytes, destino: Path) -> None:
    """Extrae el zipball de GitHub quitando la carpeta raíz, sin permitir rutas fuera de `destino`."""
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    raiz = destino.resolve()
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        for info in z.infolist():
            partes = Path(info.filename).parts[1:]
            if not partes or info.is_dir():
                continue
            objetivo = (destino.joinpath(*partes)).resolve()
            if not objetivo.is_relative_to(raiz):
                raise ValueError(f"ruta peligrosa en el .zip: {info.filename}")
            objetivo.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, open(objetivo, "wb") as dst:
                shutil.copyfileobj(src, dst)


def editables(repo: Path) -> list[str]:
    rutas = []
    for p in repo.rglob("*"):
        rel = p.relative_to(repo).as_posix()
        if not p.is_file() or p.suffix not in EXTENSIONES or p.stat().st_size > 20_000:
            continue
        if rel == "index.html" or (rel.startswith("src/") and not re.search(r"(\.test\.|\.spec\.|__tests__)", rel)
                                   and p.name not in {"package.json", "package-lock.json"}):
            rutas.append(rel)
    return sorted(rutas)


def _prioridad(rel: str, prioritarios: list[str]) -> int:
    nombre = rel.lower()
    for i, clave in enumerate(prioritarios):
        if clave in nombre:
            return i
    return len(prioritarios) + (0 if nombre.endswith((".tsx", ".jsx")) else 5)


def _seguro(cambio: Cambio) -> str | None:
    for marca in PROHIBIDO:
        if marca.lower() in cambio.reemplazar.lower() and marca.lower() not in cambio.buscar.lower():
            return f"agrega «{marca}», que no está permitido"
    return None


def _marca_original(repo: Path) -> str | None:
    index = repo / "index.html"
    if index.exists():
        m = re.search(r"<title>\s*([^<]+?)\s*</title>", index.read_text(encoding="utf-8", errors="replace"))
        if m:
            palabra = re.split(r"[\s\-|·:]+", m.group(1))[0]
            if len(palabra) >= 3 and palabra.lower() not in {"react", "vite", "app", "home"}:
                return palabra
    return None


def _traducir(rel: str, texto: str, traducciones: dict[str, str]) -> list[Cambio]:
    """Traduce textos visibles exactos (nodos de texto y placeholder/title) con el diccionario de la categoría."""
    tabla = {k.lower(): v for k, v in traducciones.items()}
    cambios, vistos = [], set()

    def traducido(original: str) -> str | None:
        limpio = " ".join(original.split())
        destino = tabla.get(limpio.lower())
        if destino is None:
            return None
        return destino.upper() if limpio.isupper() and len(limpio) > 3 else destino

    for m in re.finditer(r">(\s*)([A-Za-z][^<>{}]{1,60}?)(\s*)<", texto):
        if (t := traducido(m.group(2))) and m.group(0) not in vistos:
            vistos.add(m.group(0))
            cambios.append(Cambio(archivo=rel, buscar=m.group(0), reemplazar=f">{m.group(1)}{t}{m.group(3)}<",
                                  motivo="texto en español"))
    # Cadenas entre comillas que coinciden EXACTO con una frase del diccionario (p. ej. listas de beneficios).
    # Solo frases de 2+ palabras: una palabra suelta entre comillas puede ser una clave o una ruta.
    for m in re.finditer(r'(?<![\w.=])"([A-Z][^"\n]{3,60})"', texto):
        if len(m.group(1).split()) >= 2 and (t := traducido(m.group(1))) and m.group(0) not in vistos:
            vistos.add(m.group(0))
            cambios.append(Cambio(archivo=rel, buscar=m.group(0), reemplazar=f'"{t}"', motivo="texto en español"))
    for m in re.finditer(r'\b(placeholder|title|aria-label)="([^"]+)"', texto):
        if (t := traducido(m.group(2))) and m.group(0) not in vistos:
            vistos.add(m.group(0))
            cambios.append(Cambio(archivo=rel, buscar=m.group(0), reemplazar=f'{m.group(1)}="{t}"',
                                  motivo="texto en español"))
    return cambios


def _plan_respaldo(repo: Path, archivos: list[str], req: dict, traducciones: dict[str, str]) -> Plan:
    """Sin modelo: marca, título, portada y textos comunes en español, con reglas fijas."""
    cambios: list[Cambio] = []
    nombre, textos = req["nombre_negocio"], req["textos"]
    marca = _marca_original(repo)
    index = (repo / "index.html").read_text(encoding="utf-8", errors="replace") if (repo / "index.html").exists() else ""
    if m := re.search(r"<title>[^<]*</title>", index):
        cambios.append(Cambio(archivo="index.html", buscar=m.group(0),
                              reemplazar=f"<title>{nombre} · {textos['eslogan']}</title>", motivo="título de la pestaña"))
    for rel in archivos:
        texto = (repo / rel).read_text(encoding="utf-8", errors="replace")
        if marca and rel != "index.html":
            for m in set(re.findall(rf">\s*{re.escape(marca)}\s*<", texto)):
                cambios.append(Cambio(archivo=rel, buscar=m, reemplazar=f">{nombre}<", motivo="nombre de la tienda"))
        if "hero" in rel.lower():
            reglas = [(r"(<h[12][^>]*>)([^<{]{6,}?)(</h[12]>)", textos["titular_portada"], "titular de la portada"),
                      (r"(<h3[^>]*>)([\s\S]*?)(</h3>)", textos["subtitulo_portada"], "subtítulo de la portada"),
                      (r"(<p[^>]*>)([\s\S]*?)(</p>)", textos["eslogan"], "eslogan"),
                      (r"(<(?:Link|button|a)\b[^>]*>)([^<{]{3,}?)(</(?:Link|button|a)>)", textos["boton_portada"],
                       "botón de la portada")]
            for patron, nuevo, motivo in reglas:
                if m := re.search(patron, texto):
                    cambios.append(Cambio(archivo=rel, buscar=m.group(0), reemplazar=f"{m.group(1)}{nuevo}{m.group(3)}",
                                          motivo=motivo))
        if req.get("idioma", "").lower().startswith("espa"):
            cambios += _traducir(rel, texto, traducciones)
    return Plan(resumen=f"Cambié la marca{f' «{marca}»' if marca else ''} por «{nombre}» y los textos principales.",
                cambios=cambios)


def _oscurecer(hexa: str, factor: float = 0.8) -> str:
    h = hexa.lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        return hexa
    return "#" + "".join(f"{int(int(h[i:i + 2], 16) * factor):02x}" for i in (0, 2, 4))


def _aplicar_tema(repo: Path, archivos: list[str], req: dict) -> list[dict]:
    """Color de marca: una hoja de estilo nueva que reemplaza los azules de Tailwind y se importa en la entrada."""
    colores = [c for c in req.get("colores", []) if re.fullmatch(r"#[0-9a-fA-F]{6}", c)]
    entrada = next((r for r in ("src/main.tsx", "src/main.jsx", "src/index.tsx", "src/index.jsx", "src/main.ts",
                                "src/main.js") if r in archivos), None)
    if not colores or not entrada:
        return []
    claro = next((c for c in colores if int(c[1:3], 16) + int(c[3:5], 16) + int(c[5:7], 16) < 600), colores[0])
    principal, oscuro = claro, _oscurecer(claro)
    reglas = [":root { --openforge-principal: %s; --openforge-oscuro: %s; }" % (principal, oscuro)]
    for tono in ("sky", "blue", "indigo"):
        for n in (400, 500, 600):
            reglas.append(f".bg-{tono}-{n}, .hover\\:bg-{tono}-{n}:hover {{ background-color: var(--openforge-principal) !important; }}")
            reglas.append(f".text-{tono}-{n}, .hover\\:text-{tono}-{n}:hover {{ color: var(--openforge-principal) !important; }}")
            reglas.append(f".border-{tono}-{n} {{ border-color: var(--openforge-principal) !important; }}")
        for n in (700, 800):
            reglas.append(f".bg-{tono}-{n}, .hover\\:bg-{tono}-{n}:hover {{ background-color: var(--openforge-oscuro) !important; }}")
    (repo / "src" / "openforge-tema.css").write_text(
        "/* Generado por OpenForge: color de marca de %s */\n%s\n" % (req["nombre_negocio"], "\n".join(reglas)),
        encoding="utf-8")
    p = repo / entrada
    texto = p.read_text(encoding="utf-8")
    imports = list(re.finditer(r"^import .*$", texto, re.M))
    if imports and "openforge-tema.css" not in texto:
        fin = imports[-1].end()
        p.write_text(texto[:fin] + '\nimport "./openforge-tema.css";' + texto[fin:], encoding="utf-8")
    return [{"archivo": "src/openforge-tema.css", "motivo": f"color de marca {principal}", "aplicado": True,
             "veces": 1, "origen": "reglas"}]


def _preparar_vista_previa(repo: Path, archivos: list[str]) -> list[dict]:
    """La vista previa vive en /preview/<id>/: el enrutador y las imágenes deben respetar esa base."""
    hechos = []
    for rel in archivos:
        p = repo / rel
        texto = p.read_text(encoding="utf-8", errors="replace")
        nuevo = texto.replace("<BrowserRouter>", "<BrowserRouter basename={import.meta.env.BASE_URL}>")
        if rel.endswith((".tsx", ".jsx")):
            nuevo = re.sub(r'src="/([^"/][^"]*)"', r'src={import.meta.env.BASE_URL + "\1"}', nuevo)
        if nuevo != texto:
            p.write_text(nuevo, encoding="utf-8")
            hechos.append({"archivo": rel, "motivo": "rutas relativas a la base (funciona en / y en subcarpetas)",
                           "aplicado": True, "veces": 1, "origen": "reglas"})
    return hechos


async def adaptar(zip_bytes: bytes, req: dict, categoria: dict, carpeta: Path, constructor: str | None,
                  solo_reglas: bool = False) -> dict:
    extraer(zip_bytes, carpeta)
    archivos = editables(carpeta)
    elegidos = sorted(archivos, key=lambda r: _prioridad(r, categoria.get("archivos_prioritarios", [])))
    contexto, total = [], 0
    for rel in elegidos:
        texto = (carpeta / rel).read_text(encoding="utf-8", errors="replace")
        if total + len(texto) > 28_000:
            continue
        contexto.append(f'<archivo ruta="{rel}">\n{texto}\n</archivo>')
        total += len(texto)
        if len(contexto) >= 10:
            break

    con_modelo = not solo_reglas
    try:
        if solo_reglas:
            raise ia.IANoDisponible("corrección: solo reglas")
        plan = await ia.estructurado(
            "adaptacion",
            "Eres el Adaptador de OpenForge. Modificas un proyecto open source existente para un negocio real, "
            "con cambios pequeños y seguros. Solo cambias textos visibles, marca, colores y estilos; no cambias la "
            "lógica, las dependencias ni agregas URLs o scripts.",
            f"Requisitos:\n{req}\n\nArchivos que puedes editar: {', '.join(archivos)}\n\n"
            + "\n\n".join(contexto)
            + "\n\nDevuelve cambios «buscar → reemplazar» para que la tienda use el nombre, textos, colores y "
              "productos del negocio. `buscar` debe copiarse exacto del archivo.",
            Plan, max_tokens=6000)
    except ia.IANoDisponible:
        plan, con_modelo = _plan_respaldo(carpeta, archivos, req, categoria.get("traducciones_es", {})), False

    aplicados = []
    for c in plan.cambios[:80]:
        p = carpeta / c.archivo
        registro = {"archivo": c.archivo, "motivo": c.motivo, "buscar": c.buscar[:200], "reemplazar": c.reemplazar[:200],
                    "origen": "modelo" if con_modelo else "reglas"}
        if c.archivo not in archivos:
            aplicados.append({**registro, "aplicado": False, "razon": "archivo no permitido"})
            continue
        if razon := _seguro(c):
            aplicados.append({**registro, "aplicado": False, "razon": razon})
            continue
        texto = p.read_text(encoding="utf-8", errors="replace")
        veces = texto.count(c.buscar) if c.buscar else 0
        if not veces:
            aplicados.append({**registro, "aplicado": False, "razon": "el texto a buscar no está en el archivo"})
            continue
        p.write_text(texto.replace(c.buscar, c.reemplazar), encoding="utf-8")
        aplicados.append({**registro, "aplicado": True, "veces": veces})

    tema = _aplicar_tema(carpeta, archivos, req)
    vista_previa = tema + (_preparar_vista_previa(carpeta, archivos) if constructor == "Vite" else [])
    return {"resumen": plan.resumen, "cambios": aplicados, "vista_previa": vista_previa,
            "archivos_editables": len(archivos), "archivos_leidos": len(contexto), "con_modelo": con_modelo}
