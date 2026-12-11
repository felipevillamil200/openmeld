"""API de OpenForge AI."""
import asyncio
import json
import os
import secrets
import time

import httpx
from collections import defaultdict, deque
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv()

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import FileResponse, StreamingResponse  # noqa: E402

from . import categorias, despliegue, ia, orquestador, store  # noqa: E402
from .herramientas import github, licencias  # noqa: E402
from .models import Despliegue, Eleccion, NuevoProyecto, Respuestas  # noqa: E402
from .validacion import sandbox  # noqa: E402

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")  # cómo se llama la API a sí misma
PROYECTOS_POR_HORA = int(os.getenv("OPENFORGE_PROYECTOS_POR_HORA", "10"))

app = FastAPI(title="OpenForge AI")
# Sin cookies ni sesiones: el id del proyecto (aleatorio) es la llave. Abrir CORS no expone nada más.
app.add_middleware(CORSMiddleware, allow_origins=[o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",")],
                   allow_methods=["*"], allow_headers=["*"])
store.load()


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


def _proyecto(pid: str) -> dict:
    p = store.get_project(pid)
    if not p:
        raise HTTPException(404, "Proyecto no encontrado")
    return p


_creados: dict[str, deque] = defaultdict(deque)


def _limitar(request: Request) -> None:
    """Cada proyecto gasta IA y construye código: tope por visitante y por hora."""
    ip = request.headers.get("x-forwarded-for", "").split(",")[0].strip() or (request.client.host if request.client else "?")
    ahora, cola = time.monotonic(), _creados[ip]
    while cola and ahora - cola[0] > 3600:
        cola.popleft()
    if len(cola) >= PROYECTOS_POR_HORA:
        raise HTTPException(429, "Llegaste al límite de proyectos por hora. Intenta más tarde.")
    cola.append(ahora)


@app.get("/api/health")
def health():
    return {"ok": True, "ia": ia.estado(), "aislamiento": sandbox.descripcion(), "hosting": despliegue.estado(),
            "categorias": [{"id": c["id"], "nombre": c["nombre"]} for c in categorias.CATEGORIAS.values()]}


# --- Flujo del proyecto ----------------------------------------------------------------------------

@app.post("/api/projects")
async def crear(body: NuevoProyecto, request: Request, tasks: BackgroundTasks):
    _limitar(request)
    pid = secrets.token_urlsafe(12)
    await store.put_project({"id": pid, "descripcion": body.descripcion, "modo": body.modo, "status": "trabajando",
                             "creado": _ahora(), "uso": ia.uso_nuevo(), "events": []})
    tasks.add_task(orquestador.entrevistar, pid)
    return {"id": pid}


@app.get("/api/projects/{pid}")
def ver(pid: str):
    p = _proyecto(pid)
    return {**{k: v for k, v in p.items() if k != "events"}, "events": p["events"],
            "entrega": orquestador.ruta_entrega(pid).exists()}


@app.post("/api/projects/{pid}/answers")
async def responder(pid: str, body: Respuestas, tasks: BackgroundTasks):
    p = _proyecto(pid)
    if p["status"] != "entrevista":
        raise HTTPException(409, "Este proyecto no está esperando respuestas.")
    await store.update(pid, status="trabajando")
    tasks.add_task(orquestador.investigar, pid, {k[:40]: v[:500] for k, v in body.respuestas.items()})
    return {"ok": True}


@app.post("/api/projects/{pid}/approve")
async def aprobar(pid: str, body: Eleccion, tasks: BackgroundTasks):
    p = _proyecto(pid)
    if p["status"] != "esperando_aprobacion":
        raise HTTPException(409, "Este proyecto no está esperando tu elección.")
    cand = next((c for c in p["candidatos"] if c["repo"] == body.repo), None)
    if cand is None:
        raise HTTPException(422, "Ese repositorio no está entre los candidatos evaluados.")
    if cand["excluido"]:
        raise HTTPException(422, f"{body.repo} no se puede usar: {cand['razon_exclusion']}")
    await store.update(pid, status="trabajando", elegido=body.repo)
    await store.add_event(pid, {"t": _ahora(), "agente": "Tú", "estado": "listo",
                                "mensaje": f"Elegiste {body.repo}", "datos": None})
    tasks.add_task(orquestador.construir, pid, body.repo, API_URL)
    return {"ok": True}


@app.get("/api/projects/{pid}/events")
async def eventos(pid: str, request: Request):
    """Progreso de los agentes en vivo (Server-Sent Events)."""
    _proyecto(pid)

    async def stream():
        enviados = 0
        while not await request.is_disconnected():
            p = store.get_project(pid)
            for ev in p["events"][enviados:]:
                yield f"data: {json.dumps(ev, ensure_ascii=False)}\n\n"
            enviados = len(p["events"])
            if p["status"] != "trabajando":
                yield f"event: fin\ndata: {json.dumps({'status': p['status']})}\n\n"
                return
            await asyncio.sleep(0.4)

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.get("/api/projects/{pid}/report")
def informe(pid: str):
    p = _proyecto(pid)
    if p["status"] != "listo":
        raise HTTPException(409, "El informe aún no está listo.")
    return {k: p.get(k) for k in ("veredicto", "informe", "validacion", "adaptacion", "aislamiento", "base", "uso")}


@app.get("/api/projects/{pid}/entrega.zip")
def entrega(pid: str):
    _proyecto(pid)
    ruta = orquestador.ruta_entrega(pid)
    if not ruta.exists():
        raise HTTPException(404, "El proyecto todavía no está listo.")
    return FileResponse(ruta, media_type="application/zip", filename=f"openforge-{pid[:8]}.zip")


@app.get("/api/projects/{pid}/captura.png")
def captura(pid: str):
    _proyecto(pid)
    ruta = orquestador.ruta_captura(pid)
    if not ruta.exists():
        raise HTTPException(404, "Sin captura")
    return FileResponse(ruta, media_type="image/png")


@app.post("/api/projects/{pid}/deploy")
async def desplegar(pid: str, body: Despliegue):
    p = _proyecto(pid)
    prov = despliegue.PROVEEDORES[body.proveedor]
    if not prov.implementado:
        raise HTTPException(501, f"El conector de {prov.nombre} está en camino.")
    if not prov.conectado():
        raise HTTPException(412, f"Conecta tu cuenta de {prov.nombre} (token en el servidor) para desplegar.")
    carpeta = orquestador.ruta_despliegue(pid)
    if p["status"] != "listo" or not (carpeta / "index.html").exists():
        raise HTTPException(409, "No hay una construcción lista para desplegar.")
    verif = await prov.verificar()
    if not verif["ok"]:
        raise HTTPException(401, f"{prov.nombre}: {verif['detalle']}")
    nombre = "openforge-" + "".join(ch for ch in p["requisitos"]["nombre_negocio"].lower() if ch.isalnum())[:30]
    try:
        resultado = await prov.desplegar(carpeta, nombre)
    except (RuntimeError, httpx.HTTPError) as exc:
        raise HTTPException(502, str(exc)) from exc
    await store.update(pid, despliegue={"proveedor": body.proveedor, **resultado})
    return resultado


@app.get("/api/projects/{pid}/deploy")
async def estado_despliegue(pid: str):
    d = _proyecto(pid).get("despliegue")
    if not d:
        raise HTTPException(404, "Sin despliegue")
    actual = await despliegue.PROVEEDORES[d["proveedor"]].estado(d["id"])
    await store.update(pid, despliegue={**d, **actual})
    return actual


@app.get("/preview/{pid}/{ruta:path}")
def vista_previa(pid: str, ruta: str = ""):
    """Sirve la aplicación construida. Rutas desconocidas → index.html (aplicaciones de una página)."""
    raiz = orquestador.ruta_previa(pid).resolve()
    if not (raiz / "index.html").exists():
        raise HTTPException(404, "Sin vista previa")
    archivo = (raiz / ruta).resolve()
    if not archivo.is_relative_to(raiz) or not archivo.is_file():
        archivo = raiz / "index.html"
    return FileResponse(archivo)


# --- Herramientas sueltas (las usa también el servidor MCP) ----------------------------------------

@app.get("/api/github/search")
async def buscar(q: str):
    repos, fallidas = await github.buscar_repos([q[:200]], por_consulta=10)
    return {"repos": repos, "fallo": bool(fallidas)}


@app.get("/api/github/repo/{owner}/{name}")
async def analizar(owner: str, name: str, modo: str = "comercial"):
    datos = await github.repo(f"{owner}/{name}")
    if not datos:
        raise HTTPException(404, "Repositorio no encontrado")
    cat = categorias.CATEGORIAS["tiendas"]
    from .agentes import evaluador

    return (await evaluador.evaluar([datos], {}, cat, modo))["candidatos"][0]


@app.get("/api/github/license/{owner}/{name}")
async def licencia(owner: str, name: str, modo: str = "comercial"):
    datos = await github.repo(f"{owner}/{name}")
    if not datos:
        raise HTTPException(404, "Repositorio no encontrado")
    return {"repo": datos["repo"], **licencias.revisar({"licencia": datos["licencia"]}, modo)}
