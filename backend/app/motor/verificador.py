"""Agente Verificador: comprueba que lo entregado funciona y contiene solo lo aprobado.

Cada comprobación devuelve {nombre, ok, detalle}; la web las muestra tal cual. Con
OPENMELD_VERIFICAR_BUILD=1 también instala y compila el proyecto entregado (`npm install` +
`npm run build`), lo que tarda alrededor de un minuto pero demuestra que el ensamblaje funciona.
"""
import asyncio
import io
import json
import os
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

import httpx

from .. import store


def _ok(nombre: str, ok: bool, detalle: str) -> dict:
    return {"nombre": nombre, "ok": ok, "detalle": detalle}


async def _publicacion(api_url: str, ruta_api: str, slug: str) -> dict:
    nombre = "La versión publicada responde"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{api_url.rstrip('/')}{ruta_api}")
        ok = r.status_code == 200 and r.json().get("slug") == slug
        return _ok(nombre, ok, f"GET {ruta_api} → {r.status_code}")
    except httpx.HTTPError:
        # Si el servidor no puede llamarse a sí mismo (p. ej. detrás de un proxy), revisa el almacén.
        ok = store.project_by_slug(slug) is not None
        return _ok(nombre, ok, "Comprobado en el almacén (la API no pudo llamarse a sí misma)")


def _contenido(zip_bytes: bytes, aprobadas: list[dict], excluidas: list[dict]) -> list[dict]:
    z = zipfile.ZipFile(io.BytesIO(zip_bytes))
    nombres = z.namelist()
    raiz = nombres[0].split("/")[0]
    leer = lambda ruta: z.read(f"{raiz}/{ruta}").decode("utf-8")  # noqa: E731

    importados = set(re.findall(r'from "\./conectores/([^"]+)"', leer("src/piezas.js")))
    esperados = {p["conector"] for p in aprobadas}
    conectores = {n.rsplit("/", 1)[1] for n in nombres if "/src/conectores/" in n}
    deps = set(json.loads(leer("package.json")).get("dependencies", {}))
    deps_esperadas = {p["npm"]["paquete"] for p in aprobadas if p.get("npm")}
    licencias = leer("THIRD_PARTY_LICENSES.md")
    sin_licencia = [p["repo"] for p in aprobadas if p["repo"] not in licencias]
    con_texto = sum(1 for p in aprobadas if f"## {p['nombre']}" in licencias
                    and "```text" in licencias.split(f"## {p['nombre']}", 1)[1].split("\n## ", 1)[0])
    colados = [p["repo"] for p in excluidas
               if p.get("conector") in conectores or (p.get("npm") or {}).get("paquete") in deps]

    return [
        _ok("Solo las piezas aprobadas están en el código", importados == esperados == conectores,
            f"{len(importados)} conectores importados: {', '.join(sorted(importados)) or 'ninguno'}"),
        _ok("Las dependencias coinciden con lo aprobado", deps == deps_esperadas,
            ", ".join(sorted(deps)) or "sin dependencias npm"),
        _ok("Cada pieza trae su licencia", not sin_licencia,
            f"{con_texto} de {len(aprobadas)} con el texto completo descargado de GitHub"
            if not sin_licencia else f"Faltan: {', '.join(sin_licencia)}"),
        _ok("Nada de lo excluido se coló", not colados,
            "Ninguna pieza excluida aparece" if not colados else f"Se colaron: {', '.join(colados)}"),
    ]


async def _compilar(zip_bytes: bytes) -> dict:
    nombre = "El proyecto entregado se instala y compila"
    npm = shutil.which("npm")
    if not npm:
        return _ok(nombre, False, "npm no está instalado en el servidor")
    tmp = Path(tempfile.mkdtemp(prefix="openmeld-build-"))
    try:
        zipfile.ZipFile(io.BytesIO(zip_bytes)).extractall(tmp)
        carpeta = next(tmp.iterdir())
        for args in (["install", "--no-audit", "--no-fund", "--loglevel=error"], ["run", "build"]):
            proc = await asyncio.create_subprocess_exec(npm, *args, cwd=carpeta, stdout=asyncio.subprocess.PIPE,
                                                        stderr=asyncio.subprocess.STDOUT)
            try:
                salida, _ = await asyncio.wait_for(proc.communicate(), timeout=240)
            except asyncio.TimeoutError:
                proc.kill()
                return _ok(nombre, False, f"npm {args[0]} tardó demasiado")
            if proc.returncode != 0:
                ultima = salida.decode(errors="replace").strip().splitlines()[-1:] or [""]
                return _ok(nombre, False, f"npm {args[0]} falló: {ultima[0][:160]}")
        dist = carpeta / "dist" / "index.html"
        peso = sum(f.stat().st_size for f in (carpeta / "dist").rglob("*") if f.is_file()) // 1024
        return _ok(nombre, dist.exists(), f"npm install + npm run build: dist/ de {peso} KB")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


async def verificar(api_url: str, ruta_api: str, slug: str, zip_bytes: bytes,
                    aprobadas: list[dict], excluidas: list[dict]) -> list[dict]:
    resultados = [await _publicacion(api_url, ruta_api, slug)]
    try:
        resultados += _contenido(zip_bytes, aprobadas, excluidas)
    except (KeyError, ValueError, zipfile.BadZipFile) as exc:
        resultados.append(_ok("El paquete entregado está completo", False, f"No se pudo leer: {exc}"))
    if os.getenv("OPENMELD_VERIFICAR_BUILD") == "1":
        resultados.append(await _compilar(zip_bytes))
    return resultados
