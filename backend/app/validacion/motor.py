"""Motor de validación: herramientas convencionales, no IA.

Detecta la tecnología del proyecto y corre lo que aplica: instalación, ESLint, construcción, npm audit,
Semgrep y Trivy (si están instalados), pruebas del proyecto y una prueba de humo sobre la vista previa.
Una herramienta que no está instalada aparece como «omitida» con el motivo: nunca se marca como
superada una prueba que no se ejecutó.
"""
import json
import re
import shutil
from pathlib import Path

import httpx

from . import navegador, sandbox


def _r(id: str, nombre: str, categoria: str, herramienta: str, estado: str, detalle: str, segundos: int = 0) -> dict:
    return {"id": id, "nombre": nombre, "categoria": categoria, "herramienta": herramienta, "estado": estado,
            "detalle": detalle, "segundos": segundos}


def _cola(salida: str, n: int = 3) -> str:
    lineas = [l.strip() for l in salida.strip().splitlines() if l.strip()]
    return " · ".join(lineas[-n:])[:400]


def detectar(repo: Path) -> dict:
    if (repo / "package.json").exists():
        pkg = json.loads((repo / "package.json").read_text(encoding="utf-8", errors="replace"))
        deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
        return {"pila": "node", "scripts": pkg.get("scripts", {}), "vite": "vite" in deps}
    if (repo / "requirements.txt").exists() or (repo / "pyproject.toml").exists():
        return {"pila": "python", "scripts": {}, "vite": False}
    return {"pila": "desconocida", "scripts": {}, "vite": False}


async def validar(repo: Path, base: str, dist_destino: Path, url_vista_previa: str,
                  nombre_negocio: str = "", captura: Path | None = None, despliegue: Path | None = None) -> list[dict]:
    info = detectar(repo)
    res: list[dict] = []
    licencia = next((p.name for p in repo.iterdir() if p.name.upper().startswith(("LICENSE", "LICENCE", "COPYING"))), None)
    res.append(_r("licencia", "Aviso de licencia conservado", "Licencias", "OpenForge", "ok" if licencia else "fallo",
                  f"{licencia} se entrega con el proyecto" if licencia else "el proyecto no trae archivo de licencia"))
    if info["pila"] != "node":
        res.append(_r("pila", "Tecnología soportada", "Construcción", "OpenForge", "fallo",
                      f"pila {info['pila']}: el MVP construye proyectos Node (npm)"))
        return res
    scripts = info["scripts"]

    # 1. Instalación (sin scripts de instalación: es donde un paquete malicioso ejecutaría código)
    r = await sandbox.ejecutar(["npm", "install", "--ignore-scripts", "--no-audit", "--no-fund", "--loglevel=error"],
                               repo, timeout=420, red=True)
    ok = r["codigo"] == 0
    res.append(_r("instalacion", "Instalación de dependencias", "Construcción", "npm install --ignore-scripts",
                  "ok" if ok else "fallo", "dependencias instaladas" if ok else _cola(r["salida"]), r["segundos"]))
    if not ok:
        return res

    # 2. Calidad
    if "lint" in scripts:
        r = await sandbox.ejecutar(["npm", "run", "lint"], repo, timeout=180)
        m = re.search(r"(\d+) problems?", r["salida"])
        res.append(_r("eslint", "Calidad del código", "Calidad", "ESLint (script lint del proyecto)",
                      "ok" if r["codigo"] == 0 else "aviso",
                      "sin problemas" if r["codigo"] == 0 else (f"{m.group(1)} problemas" if m else _cola(r["salida"], 2)),
                      r["segundos"]))
    else:
        res.append(_r("eslint", "Calidad del código", "Calidad", "ESLint", "omitida", "el proyecto no define un script lint"))

    # 3. Construcción
    args = ["npm", "run", "build"] + (["--", f"--base={base}"] if info["vite"] else [])
    r = await sandbox.ejecutar(args, repo, timeout=300)
    dist = next((repo / d for d in ("dist", "build", "out") if (repo / d / "index.html").exists()), None)
    construido = r["codigo"] == 0 and dist is not None
    peso = sum(f.stat().st_size for f in dist.rglob("*") if f.is_file()) // 1024 if dist else 0
    res.append(_r("build", "Construcción", "Construcción", "npm run build", "ok" if construido else "fallo",
                  f"{dist.name}/ generado ({peso} KB)" if construido else _cola(r["salida"]), r["segundos"]))

    # 4. Dependencias
    r = await sandbox.ejecutar(["npm", "audit", "--json"], repo, timeout=120, red=True)
    try:
        v = json.loads(r["salida"])["metadata"]["vulnerabilities"]
        graves = v.get("high", 0) + v.get("critical", 0)
        res.append(_r("npm_audit", "Vulnerabilidades conocidas", "Dependencias", "npm audit",
                      "ok" if v.get("total", 0) == 0 else ("aviso" if graves == 0 else "fallo"),
                      f"{v.get('critical', 0)} críticas, {v.get('high', 0)} altas, {v.get('moderate', 0)} moderadas, "
                      f"{v.get('low', 0)} bajas", r["segundos"]))
    except (ValueError, KeyError, TypeError):
        res.append(_r("npm_audit", "Vulnerabilidades conocidas", "Dependencias", "npm audit", "aviso",
                      "no se pudo leer el resultado: " + _cola(r["salida"], 1), r["segundos"]))

    # 5. Seguridad (herramientas opcionales del servidor)
    if shutil.which("semgrep"):
        r = await sandbox.ejecutar(["semgrep", "scan", "--config", "auto", "--json", "--quiet"], repo, timeout=300, red=True)
        try:
            n = len(json.loads(r["salida"]).get("results", []))
            res.append(_r("semgrep", "Patrones peligrosos", "Seguridad", "Semgrep", "ok" if n == 0 else "aviso",
                          f"{n} hallazgos", r["segundos"]))
        except ValueError:
            res.append(_r("semgrep", "Patrones peligrosos", "Seguridad", "Semgrep", "aviso", _cola(r["salida"], 1)))
    else:
        res.append(_r("semgrep", "Patrones peligrosos", "Seguridad", "Semgrep", "omitida",
                      "Semgrep no está instalado en este servidor"))
    if shutil.which("trivy"):
        r = await sandbox.ejecutar(["trivy", "fs", "--scanners", "vuln", "--format", "json", "--quiet", "."], repo,
                                   timeout=300, red=True)
        try:
            n = sum(len(x.get("Vulnerabilities") or []) for x in json.loads(r["salida"]).get("Results", []))
            res.append(_r("trivy", "Componentes vulnerables", "Seguridad", "Trivy", "ok" if n == 0 else "aviso",
                          f"{n} vulnerabilidades", r["segundos"]))
        except ValueError:
            res.append(_r("trivy", "Componentes vulnerables", "Seguridad", "Trivy", "aviso", _cola(r["salida"], 1)))
    else:
        res.append(_r("trivy", "Componentes vulnerables", "Seguridad", "Trivy", "omitida",
                      "Trivy no está instalado en este servidor"))

    # 6. Pruebas del propio proyecto
    test = scripts.get("test", "")
    if test and "no test specified" not in test:
        r = await sandbox.ejecutar(["npm", "test"], repo, timeout=240)
        res.append(_r("pruebas", "Pruebas del proyecto", "Pruebas", "npm test", "ok" if r["codigo"] == 0 else "fallo",
                      "pasaron" if r["codigo"] == 0 else _cola(r["salida"]), r["segundos"]))
    else:
        res.append(_r("pruebas", "Pruebas del proyecto", "Pruebas", "npm test", "omitida",
                      "el proyecto no define un script test"))

    # 7. Prueba de humo: la vista previa responde y carga su JavaScript
    if construido:
        if dist_destino.exists():
            shutil.rmtree(dist_destino)
        shutil.copytree(dist, dist_destino)
        if despliegue is not None and info["vite"]:  # misma app, servida desde la raíz del dominio
            r = await sandbox.ejecutar(["npm", "run", "build", "--", "--base=/", "--outDir=dist-openforge"], repo, timeout=300)
            if r["codigo"] == 0 and (repo / "dist-openforge" / "index.html").exists():
                if despliegue.exists():
                    shutil.rmtree(despliegue)
                shutil.move(str(repo / "dist-openforge"), despliegue)
        humo = await _humo(url_vista_previa)
        res.append(humo)
        if not navegador.disponible():
            res.append(_r("navegador", "Recorrido de un cliente", "Pruebas", "Playwright", "omitida",
                          "Playwright no está instalado en este servidor"))
        elif humo["estado"] == "ok" and captura is not None:
            res.append(await navegador.probar(url_vista_previa, nombre_negocio, captura))
    return res


async def _humo(url: str) -> dict:
    try:
        async with httpx.AsyncClient(timeout=10) as c:
            pagina = await c.get(url)
            scripts = re.findall(r'<script[^>]+src="([^"]+)"', pagina.text)
            cargados = [(await c.get(httpx.URL(url).join(s))).status_code == 200 for s in scripts]
        ok = pagina.status_code == 200 and bool(scripts) and all(cargados)
        detalle = (f"la página responde y carga {len(scripts)} script(s)" if ok
                   else f"respuesta {pagina.status_code}, scripts cargados {sum(cargados)}/{len(scripts)}")
    except httpx.HTTPError as exc:
        ok, detalle = False, f"no respondió: {exc.__class__.__name__}"
    return _r("humo", "La vista previa abre", "Pruebas", "Prueba de humo HTTP", "ok" if ok else "fallo", detalle)
