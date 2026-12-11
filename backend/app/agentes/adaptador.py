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


def _plan_respaldo(repo: Path, archivos: list[str], req: dict) -> Plan:
    """Sin modelo: cambia la marca, el título y el titular de la portada con reglas fijas."""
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
            if m := re.search(r"(<h[12][^>]*>)\s*([^<{]{6,}?)\s*(</h[12]>)", texto):
                cambios.append(Cambio(archivo=rel, buscar=m.group(0),
                                      reemplazar=f"{m.group(1)}{textos['titular_portada']}{m.group(3)}",
                                      motivo="titular de la portada"))
    return Plan(resumen=f"Cambié la marca{f' «{marca}»' if marca else ''} por «{nombre}» y los textos principales.",
                cambios=cambios)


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
        plan, con_modelo = _plan_respaldo(carpeta, archivos, req), False

    aplicados = []
    for c in plan.cambios[:25]:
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

    vista_previa = _preparar_vista_previa(carpeta, archivos) if constructor == "Vite" else []
    return {"resumen": plan.resumen, "cambios": aplicados, "vista_previa": vista_previa,
            "archivos_editables": len(archivos), "archivos_leidos": len(contexto), "con_modelo": con_modelo}
