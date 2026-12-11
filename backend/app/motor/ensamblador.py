"""Agente Ensamblador: arma el proyecto entregable con las piezas aprobadas y nada más.

Por cada pieza aprobada:
- copia su **conector** (el archivo que la integra) desde la plantilla del kit;
- lo importa en `src/piezas.js`, que el Ensamblador escribe aquí: lo que no se aprobó no se importa;
- agrega su paquete npm, en versión fija, a `package.json`;
- copia el texto completo de su licencia (descargado de GitHub) a `THIRD_PARTY_LICENSES.md`.

El resultado es un .zip que se puede abrir, instalar (`npm install`) y publicar en cualquier hosting,
además de la versión que OpenMeld publica en su propia URL.
"""
import io
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from .kit import Kit


def _piezas_js(piezas: list[dict]) -> str:
    lineas = ["// Generado por el Ensamblador de OpenMeld: solo las piezas que aprobaste.", ""]
    nombres = []
    for p in piezas:
        nombre = p["id"].replace("-", "_")
        lineas.append(f'import * as {nombre} from "./conectores/{p["conector"]}";')
        nombres.append(nombre)
    lineas += ["", f"export default [{', '.join(nombres)}];", ""]
    return "\n".join(lineas)


def _licencias(piezas: list[dict], textos: dict[str, str | None]) -> str:
    partes = ["# Licencias de terceros", "",
              "Este proyecto incluye las siguientes piezas de código abierto. Sus licencias exigen "
              "conservar estos avisos.", ""]
    for p in piezas:
        partes += [f"## {p['nombre']} — {p['repo']}", "",
                   f"- Licencia: {p['licencia']} (veredicto del Revisor: {p['veredicto']})",
                   f"- Código: https://github.com/{p['repo']}", ""]
        texto = textos.get(p["repo"])
        if texto:
            partes += ["```text", texto.strip(), "```", ""]
        else:
            partes += [f"Texto de la licencia no disponible al armar; consúltalo en "
                       f"https://github.com/{p['repo']}/blob/HEAD/LICENSE", ""]
    return "\n".join(partes)


def _readme(kit: Kit, producto: dict, piezas: list[dict], url: str) -> str:
    filas = "\n".join(f"| {p['nombre']} | [{p['repo']}](https://github.com/{p['repo']}) | {p['licencia']} | "
                      f"{p.get('que_hace', '')} |" for p in piezas)
    extra = ""
    if any(p["id"] == "album_fotos" for p in piezas):
        extra = ("\n## Álbum de fotos\n\nEl álbum usa [Immich](https://github.com/immich-app/immich), que se "
                 "instala en un servidor propio con Docker siguiendo su guía oficial. Pon el enlace del álbum "
                 "compartido en `album_url` dentro de `src/invitacion.json`.\n\n"
                 "Immich es AGPL-3.0: el Revisor solo lo permite para uso personal.\n")
    return f"""# {producto.get('textos', {}).get('titulo', kit.nombre)}

Armado por los agentes de OpenMeld con el kit «{kit.nombre}»: {kit.que_arma}.

Versión publicada: {url}

## Piezas de código abierto que usa

| Pieza | Repositorio | Licencia | Qué hace |
|---|---|---|---|
{filas}

Las licencias completas están en `THIRD_PARTY_LICENSES.md`.

## Cómo publicarlo tú

```
npm install
npm run build
```

Sube la carpeta `dist/` a cualquier hosting de páginas estáticas (Vercel, Netlify, GitHub Pages).
Las confirmaciones se guardan en la API de OpenMeld configurada en `src/config.js`.
{extra}"""


def ensamblar(kit: Kit, producto: dict, piezas: list[dict], textos_licencia: dict[str, str | None],
              api_url: str, url: str, uso: dict) -> tuple[bytes, dict]:
    """Devuelve (bytes del .zip, manifiesto)."""
    archivos = kit.archivos_base(producto, api_url)

    paquete = json.loads(archivos.pop("package.base.json"))
    paquete["name"] = producto["slug"]
    paquete["dependencies"] = {p["npm"]["paquete"]: p["npm"]["version"] for p in piezas if p.get("npm")}
    archivos["package.json"] = json.dumps(paquete, ensure_ascii=False, indent=2) + "\n"

    for p in piezas:
        archivos[f"src/conectores/{p['conector']}"] = (kit.plantilla / "src" / "conectores" / p["conector"]).read_text(encoding="utf-8")
    archivos["src/piezas.js"] = _piezas_js(piezas)

    modelo = producto.get("plantilla", {}).get("modelo")
    if modelo and any(p["id"] == "modelo_3d" for p in piezas):
        glb = Path(__file__).resolve().parents[3] / "frontend" / "public" / modelo.lstrip("/")
        if glb.exists():
            archivos[f"public{modelo}"] = glb.read_bytes()

    archivos["THIRD_PARTY_LICENSES.md"] = _licencias(piezas, textos_licencia)
    archivos["README.md"] = _readme(kit, producto, piezas, url)
    manifiesto = {
        "openmeld": 1,
        "kit": kit.id,
        "slug": producto["slug"],
        "url": url,
        "armado": datetime.now(timezone.utc).isoformat(),
        "piezas": [{k: p.get(k) for k in ("id", "repo", "licencia", "veredicto", "estrellas", "fuente")}
                   | {"npm": (p.get("npm") or {}).get("paquete"), "version": (p.get("npm") or {}).get("version")}
                   for p in piezas],
        "uso_modelo": uso,
    }
    archivos["openmeld.json"] = json.dumps(manifiesto, ensure_ascii=False, indent=2) + "\n"

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for ruta, contenido in sorted(archivos.items()):
            z.writestr(f"{producto['slug']}/{ruta}", contenido)
    return buf.getvalue(), manifiesto
