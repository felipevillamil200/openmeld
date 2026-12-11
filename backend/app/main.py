"""API de OpenMeld."""
import asyncio
import json
import os
import secrets
import time
from collections import defaultdict, deque
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv()

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import FileResponse, StreamingResponse  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from . import store  # noqa: E402
from .kits.invitaciones import perseguidor  # noqa: E402
from .motor import llm, pipeline  # noqa: E402
from .motor.registro import KITS  # noqa: E402
from .models import Aprobacion, GuestsIn, NewProject, RsvpIn  # noqa: E402

PUBLIC_URL = os.getenv("PUBLIC_URL", "http://localhost:5173")  # dónde vive la web
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")  # cómo se llama la API a sí misma

app = FastAPI(title="OpenMeld")
PROYECTOS_POR_HORA = int(os.getenv("OPENMELD_PROYECTOS_POR_HORA", "20"))  # por visitante (IP)

# Sin cookies ni sesiones: la llave del panel va en la ruta, así que abrir CORS no expone nada y
# permite que el proyecto entregado (.zip) y el panel de Deska llamen a la API desde otro dominio.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",")],
    allow_methods=["*"],
    allow_headers=["*"],
)
store.load()


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


def _proyecto(pid: str) -> dict:
    project = store.get_project(pid)
    if not project:
        raise HTTPException(404, "Proyecto no encontrado")
    return project


@app.get("/api/health")
def health():
    return {"ok": True, "modo_prueba": llm.mock_mode(), "modelo": llm.MODEL,
            "tope_tokens_por_proyecto": llm.TOPE_POR_PROYECTO,
            "kits": [{"id": k.id, "nombre": k.nombre, "que_arma": k.que_arma} for k in KITS]}


_creados: dict[str, deque] = defaultdict(deque)


def _limitar(request: Request) -> None:
    """Cada proyecto gasta modelo: tope de proyectos por visitante y por hora."""
    ip = request.headers.get("x-forwarded-for", "").split(",")[0].strip() or (request.client.host if request.client else "?")
    ahora, cola = time.monotonic(), _creados[ip]
    while cola and ahora - cola[0] > 3600:
        cola.popleft()
    if len(cola) >= PROYECTOS_POR_HORA:
        raise HTTPException(429, "Llegaste al límite de proyectos por hora. Intenta más tarde.")
    cola.append(ahora)


# --- Anfitrión -----------------------------------------------------------------------------------

@app.post("/api/projects")
async def crear_proyecto(body: NewProject, request: Request, tasks: BackgroundTasks):
    _limitar(request)
    pid = secrets.token_urlsafe(16)  # también es la llave del panel: no se puede adivinar
    await store.put_project({"id": pid, "descripcion": body.descripcion, "modo": body.modo,
                             "status": "trabajando", "creado": _ahora(), "uso": llm.uso_nuevo(),
                             "events": [], "guests": [], "rsvps": []})
    tasks.add_task(pipeline.explorar, pid)
    return {"id": pid}


@app.get("/api/projects/{pid}")
def ver_proyecto(pid: str):
    p = _proyecto(pid)
    datos = {k: p.get(k) for k in ("id", "descripcion", "modo", "kit", "status", "url", "slug", "invitation",
                                   "events", "verificacion", "uso")}
    datos["candidatas"] = [pipeline._ficha(c) for c in p.get("candidatas", [])]
    datos["entrega"] = pipeline.ruta_entrega(pid).exists()
    return datos


@app.post("/api/projects/{pid}/approve")
async def aprobar(pid: str, body: Aprobacion, tasks: BackgroundTasks):
    """El usuario elige qué piezas usar; los agentes siguen con el armado."""
    p = _proyecto(pid)
    if p["status"] != "esperando_aprobacion":
        raise HTTPException(409, "Este proyecto no está esperando aprobación")
    validas = {c["repo"] for c in p["candidatas"] if c["veredicto"] != "excluida"}
    pedidas = set(body.repos)
    if pedidas - validas:
        raise HTTPException(422, f"No se pueden usar: {', '.join(sorted(pedidas - validas))}")
    await store.update(pid, status="trabajando", aprobados=sorted(pedidas))
    tasks.add_task(pipeline.armar, pid, sorted(pedidas), PUBLIC_URL, API_URL)
    return {"ok": True}


@app.get("/api/projects/{pid}/entrega.zip")
def descargar_entrega(pid: str):
    p = _proyecto(pid)
    ruta = pipeline.ruta_entrega(pid)
    if not ruta.exists():
        raise HTTPException(404, "El proyecto todavía no está armado")
    return FileResponse(ruta, media_type="application/zip", filename=f"{p.get('slug') or 'openmeld'}.zip")


@app.get("/api/projects/{pid}/events")
async def eventos(pid: str, request: Request):
    """Progreso de los agentes en vivo (Server-Sent Events)."""
    _proyecto(pid)

    async def stream():
        enviados = 0
        while True:
            if await request.is_disconnected():
                return
            p = store.get_project(pid)
            for ev in p["events"][enviados:]:
                yield f"data: {json.dumps(ev, ensure_ascii=False)}\n\n"
            enviados = len(p["events"])
            if p["status"] != "trabajando":
                yield f"event: fin\ndata: {json.dumps({'status': p['status'], 'url': p.get('url')})}\n\n"
                return
            await asyncio.sleep(0.3)

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


class InvitationPatch(BaseModel):
    fecha: str | None = None
    hora: str | None = None
    lugar: str | None = None
    direccion: str | None = None


@app.patch("/api/projects/{pid}/invitation")
async def editar_invitacion(pid: str, body: InvitationPatch):
    p = _proyecto(pid)
    if not p.get("invitation"):
        raise HTTPException(409, "La invitación todavía no está lista")

    def aplicar(project):
        for k, v in body.model_dump(exclude_none=True).items():
            project["invitation"]["evento"][k] = v
        return project["invitation"]

    return await store.mutate(pid, aplicar)


@app.post("/api/projects/{pid}/guests")
async def agregar_invitados(pid: str, body: GuestsIn):
    _proyecto(pid)

    def aplicar(project):
        for g in body.invitados:
            project["guests"].append({"id": secrets.token_hex(4), "nombre": g.nombre.strip(),
                                      "telefono": g.telefono})
        return project["guests"]

    return await store.mutate(pid, aplicar)


@app.get("/api/projects/{pid}/panel")
def panel(pid: str):
    p = _proyecto(pid)
    por_invitado = {r["guest_id"]: r for r in p["rsvps"] if r.get("guest_id")}
    invitados = []
    for g in p["guests"]:
        r = por_invitado.get(g["id"])
        estado = "pendiente" if not r else ("confirmado" if r["asistira"] else "no_asiste")
        invitados.append({**g, "estado": estado, "rsvp": r})
    sueltas = [r for r in p["rsvps"] if not r.get("guest_id") or r["guest_id"] not in {g["id"] for g in p["guests"]}]
    confirmadas = [r for r in p["rsvps"] if r["asistira"]]
    return {
        "titulo": (p.get("invitation") or {}).get("textos", {}).get("titulo"),
        "url": p.get("url"),
        "invitation": p.get("invitation"),
        "invitados": invitados,
        "respuestas_sin_lista": sueltas,
        "totales": {
            "invitados": len(p["guests"]),
            "pendientes": sum(1 for i in invitados if i["estado"] == "pendiente"),
            "confirmados": len(confirmadas),
            "no_asisten": sum(1 for r in p["rsvps"] if not r["asistira"]),
            "personas": sum(1 + r["acompanantes"] for r in confirmadas),
            "restricciones": [f"{r['nombre']}: {r['restricciones']}" for r in confirmadas if r.get("restricciones")],
        },
    }


@app.post("/api/projects/{pid}/reminders")
async def recordatorios(pid: str):
    p = _proyecto(pid)
    if not p.get("url"):
        raise HTTPException(409, "La invitación todavía no está lista")
    respondieron = {r["guest_id"] for r in p["rsvps"] if r.get("guest_id")}
    pendientes = [g for g in p["guests"] if g["id"] not in respondieron]
    uso = p.get("uso") or llm.uso_nuevo()
    with llm.presupuesto(uso):
        lista, con_modelo = await perseguidor.run(p, pendientes, p["url"])
    await store.update(pid, uso=uso)
    return {"recordatorios": lista, "modo_prueba": not con_modelo, "uso": uso}


# --- Invitados (público) --------------------------------------------------------------------------

@app.get("/api/invitations/{slug}")
def ver_invitacion(slug: str, g: str | None = None):
    p = store.project_by_slug(slug)
    if not p or not p.get("invitation"):
        raise HTTPException(404, "Invitación no encontrada")
    datos = dict(p["invitation"])
    if g:  # saludo personalizado desde el enlace del recordatorio; nunca se expone la lista completa
        invitado = next((x for x in p["guests"] if x["id"] == g), None)
        datos["invitado"] = {"id": invitado["id"], "nombre": invitado["nombre"]} if invitado else None
    return datos


@app.post("/api/invitations/{slug}/rsvp")
async def confirmar(slug: str, body: RsvpIn):
    p = store.project_by_slug(slug)
    if not p:
        raise HTTPException(404, "Invitación no encontrada")
    codigo = secrets.token_hex(3).upper()

    def aplicar(project):
        valido = body.guest_id and any(x["id"] == body.guest_id for x in project["guests"])
        rsvp = {**body.model_dump(), "guest_id": body.guest_id if valido else None,
                "codigo": codigo, "t": _ahora()}
        # Si el mismo invitado responde dos veces, vale la última respuesta.
        project["rsvps"] = [r for r in project["rsvps"] if not (valido and r.get("guest_id") == body.guest_id)]
        project["rsvps"].append(rsvp)
        return rsvp

    rsvp = await store.mutate(p["id"], aplicar)
    return {"ok": True, "codigo": rsvp["codigo"], "asistira": rsvp["asistira"]}
