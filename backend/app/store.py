"""Almacén de proyectos.

Siempre guarda en un archivo JSON local (rápido y suficiente para la demo). Si están definidas
SUPABASE_URL y SUPABASE_SERVICE_ROLE_KEY, además copia cada proyecto a la tabla `projects`
(documento completo en `documento`) y cada evento de los agentes a `project_events`, y al arrancar
recupera los proyectos desde Supabase. Así un servidor que se reinicia no pierde el historial.
Todas las lecturas y escrituras pasan por este módulo.
"""
import asyncio
import json
import logging
import shutil
import os
from pathlib import Path
from datetime import datetime, timezone
from typing import Any

import httpx

def _elige_data() -> Path:
    """Evita PermissionError si /app no es escribible (p. ej. USER 1000 en Docker).

    OPENFORGE_LOCAL=1 → datos en ~/.openmeld/ (cada PC su copia; sin servidor compartido).
    """
    if os.getenv("OPENFORGE_DATA"):
        return Path(os.environ["OPENFORGE_DATA"]).expanduser()
    if os.getenv("OPENFORGE_LOCAL") == "1":
        local = Path.home() / ".openmeld" / "db.json"
        local.parent.mkdir(parents=True, exist_ok=True)
        return local
    candidato = Path(__file__).resolve().parent.parent / "data" / "db.json"
    try:
        candidato.parent.mkdir(parents=True, exist_ok=True)
        prueba = candidato.parent / ".write_test"
        prueba.write_text("ok", encoding="utf-8")
        prueba.unlink(missing_ok=True)
        return candidato
    except OSError:
        respaldo = Path("/tmp/openforge-data/db.json")
        respaldo.parent.mkdir(parents=True, exist_ok=True)
        return respaldo


DATA_FILE = _elige_data()
SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
log = logging.getLogger("openforge.store")

_lock = asyncio.Lock()
_db: dict[str, Any] = {"projects": {}, "slugs": {}, "trash": {}}
_pendientes: set[asyncio.Task] = set()


def usa_supabase() -> bool:
    return bool(SUPABASE_URL and SUPABASE_KEY)


def _cabeceras(extra: dict | None = None) -> dict:
    return {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}", **(extra or {})}


def load() -> None:
    global _db
    for fuente in (DATA_FILE, DATA_FILE.with_suffix(".bak")):
        if not fuente.exists():
            continue
        try:
            candidato=json.loads(fuente.read_text(encoding="utf-8"))
            if isinstance(candidato,dict) and isinstance(candidato.get("projects"),dict):
                _db=candidato
                _db.setdefault("projects", {})
                _db.setdefault("slugs", {})
                _db.setdefault("trash", {})
                break
        except (OSError, json.JSONDecodeError):
            continue


    if usa_supabase():
        try:
            r = httpx.get(f"{SUPABASE_URL}/rest/v1/projects", params={"select": "id,documento"},
                          headers=_cabeceras(), timeout=20)
            r.raise_for_status()
            for fila in r.json():
                if fila.get("documento"):
                    _db["projects"][fila["id"]] = fila["documento"]
        except httpx.HTTPError as exc:
            log.warning("No se pudieron leer los proyectos de Supabase: %s", exc)
    # In-memory schema migration: preserve recorded usage, remove historical
    # mandatory ceilings. Persist on the next normal project write.
    from .ia import normalizar_uso
    migrados = []
    from .agentes.evaluador import reconciliar_proyecto_politica
    for p in _db["projects"].values():
        if isinstance(p.get("uso"),dict):normalizar_uso(p["uso"])
        if (p.get("status") in ("esperando_aprobacion", "orquestacion")
                and not (p.get("plan_integracion") or {}).get("aprobado")):
            if reconciliar_proyecto_politica(p):
                migrados.append(p)
        # Historical blocking results remain historical; offer a fresh stage-4 review.
        if p.get("status")=="esperando_aprobacion" and p.get("proteccion_fuentes") and not (p.get("plan_integracion") or {}).get("aprobado") and (p.get("revision_evidencias") or {}).get("estado") != "completada" and any(r.get("nombre")=="GuardDog" and r.get("estado")=="bloqueado" for c in p.get("candidatos",[]) for r in (c.get("seguridad") or {}).get("pruebas",[])):
            p["proteccion_reintento"]=True
    if migrados or _compactar_todos():
        if not usa_supabase():
            _save()
        else:
            # Startup runs outside an event loop; persist only migrated project
            # documents synchronously, using the same public projection as _copiar.
            for project in migrados:
                doc = _documento_publico(project)
                fila = {"id": project["id"], "descripcion": project.get("descripcion", ""),
                        "categoria": project.get("categoria"), "status": project.get("status", "trabajando"),
                        "error": project.get("error"), "uso_tokens": project.get("uso") or {},
                        "documento": doc}
                try:
                    r = httpx.post(f"{SUPABASE_URL}/rest/v1/projects", json=fila,
                                   headers=_cabeceras({"Prefer": "resolution=merge-duplicates,return=minimal",
                                                      "Content-Type": "application/json"}), timeout=20)
                    r.raise_for_status()
                except httpx.HTTPError as exc:
                    log.warning("No se pudo persistir la politica migrada en Supabase para %s: %s",
                                project.get("id"), exc)


import threading

_save_lock = threading.Lock()


def _save() -> None:
    with _save_lock:
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = DATA_FILE.with_name(f"{DATA_FILE.stem}.{os.getpid()}.{threading.get_ident()}.tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(_db, f, ensure_ascii=False, indent=1)
            f.flush()
            os.fsync(f.fileno())
        # Keep the last valid database before replacing it, so a failed reload
        # or interrupted write has a recoverable local snapshot.
        respaldo = DATA_FILE.with_suffix(".bak")
        if DATA_FILE.exists():
            shutil.copy2(DATA_FILE, respaldo)
        # Windows readers/antivirus can briefly deny an atomic replacement.
        # Keep the previous valid JSON intact and retry only sharing/access
        # conflicts, not arbitrary filesystem failures. Persistent denial fails.
        import time
        for intento in range(7):
            try:
                tmp.replace(DATA_FILE)
                break
            except PermissionError as exc:
                if os.name != "nt" or getattr(exc, "winerror", None) not in (5, 32, 33) or intento == 6:
                    raise
                time.sleep(min(0.05 * (2 ** intento), 0.4))


async def _supabase(metodo: str, tabla: str, cuerpo: dict, preferir: str) -> None:
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.request(metodo, f"{SUPABASE_URL}/rest/v1/{tabla}", json=cuerpo,
                                headers=_cabeceras({"Prefer": preferir, "Content-Type": "application/json"}))
            r.raise_for_status()
    except httpx.HTTPError as exc:  # la copia en la nube nunca debe tumbar el flujo de los agentes
        log.warning("Supabase (%s): %s", tabla, exc)


def _en_segundo_plano(coro) -> None:
    tarea = asyncio.get_running_loop().create_task(coro)
    _pendientes.add(tarea)
    tarea.add_done_callback(_pendientes.discard)


def _documento_publico(project: dict) -> dict:
    """Copia sin la clave conexion (id de sesión): no debe ir a Supabase."""
    doc = json.loads(json.dumps(project, ensure_ascii=False))
    doc.pop("conexion", None)
    doc.pop("estado_investigacion",None) # Local checkpoint with remote excerpts.
    doc.pop("estado_calificacion",None)
    doc.pop("estado_planificacion",None)
    doc.pop("estado_edicion",None)
    doc.pop("auditoria_fuentes",None) # Local scanner checkpoint, not a public document.
    doc.pop("evaluaciones_piezas",None) # Private source fragments and evaluation checkpoints.
    return doc


def _copiar(project: dict) -> None:
    if not usa_supabase():
        return
    doc = _documento_publico(project)
    fila = {"id": project["id"], "descripcion": project.get("descripcion", ""), "categoria": project.get("categoria"),
            "status": project.get("status", "trabajando"),
            "error": project.get("error"), "uso_tokens": project.get("uso") or {},
            "documento": doc}
    _en_segundo_plano(_supabase("POST", "projects", fila, "resolution=merge-duplicates,return=minimal"))


def proyectos_interrumpidos():
    return [p for p in _db["projects"].values() if p.get("status")=="trabajando" and p.get("etapa_orquestacion") in ("plan","construccion","proteccion","entrevista","investigacion","recomendacion")]


def proyectos_sesion(sid: str) -> list[dict]:
    """Projects bound to this local installation, regardless of browser."""
    from .ia import sesiones
    return [p for p in _db["projects"].values()
            if not p.get("eliminado_en") and sesiones.misma_instalacion((p.get("conexion") or {}).get("sesion"), sid)]



def proyectos_papelera_sesion(sid: str) -> list[dict]:
    """Projects moved to the recycle bin for this local installation."""
    from .ia import sesiones
    return [p for p in _db["projects"].values()
            if p.get("eliminado_en") and sesiones.misma_instalacion((p.get("conexion") or {}).get("sesion"), sid)]

def get_project(project_id: str) -> dict | None:
    return _db["projects"].get(project_id)


def project_by_slug(slug: str) -> dict | None:
    pid = _db["slugs"].get(slug)
    return _db["projects"].get(pid) if pid else None


def slug_taken(slug: str) -> bool:
    return slug in _db["slugs"]


async def put_project(project: dict) -> None:
    async with _lock:
        _db["projects"][project["id"]] = project
        if project.get("slug"):
            _db["slugs"][project["slug"]] = project["id"]
        await asyncio.to_thread(_save)
        _copiar(project)


async def update(project_id: str, **fields: Any) -> dict:
    async with _lock:
        project = _db["projects"].get(project_id)
        if project is None:
            return {}
        project.update(fields)
        if project.get("slug"):
            _db["slugs"][project["slug"]] = project_id
        await asyncio.to_thread(_save)
        _copiar(project)
        return project


def _es_snapshot_proteccion(event: dict) -> bool:
    return (event.get("agente") == "Protección"
            and event.get("estado") == "trabajando"
            and isinstance((event.get("datos") or {}).get("proteccion"), dict))


def _compactar_proteccion(events: list[dict]) -> bool:
    """Keep only the latest Protección progress snapshot without shrinking len(events) for SSE."""
    cambio = False
    visto = False
    for ev in reversed(events):
        if _es_snapshot_proteccion(ev):
            if visto:
                ev["datos"] = None
                cambio = True
            else:
                visto = True
    return cambio


def _compactar_todos() -> bool:
    cambio = False
    for p in _db["projects"].values():
        evs = p.get("events")
        if isinstance(evs, list) and _compactar_proteccion(evs):
            cambio = True
    return cambio


async def add_event(project_id: str, event: dict) -> None:
    async with _lock:
        project = _db["projects"].get(project_id)
        if project is None:
            return
        if _es_snapshot_proteccion(event):
            for prev in reversed(project["events"]):
                if _es_snapshot_proteccion(prev):
                    prev["datos"] = None
                    break
        project["events"].append(event)
        await asyncio.to_thread(_save)
        _copiar(project)
        if usa_supabase():
            _en_segundo_plano(_supabase("POST", "project_events", {
                "project_id": project_id, "agente": event["agente"], "estado": event["estado"],
                "mensaje": event["mensaje"], "datos": event.get("datos")}, "return=minimal"))


async def mutate(project_id: str, fn) -> Any:
    """Aplica fn(project) bajo el candado y guarda. Devuelve lo que devuelva fn."""
    async with _lock:
        project = _db["projects"].get(project_id)
        if project is None:
            return None
        result = fn(project)
        await asyncio.to_thread(_save)
        _copiar(project)
        return result

class EliminacionOcupada(Exception):
    pass


async def eliminar_proyecto(pid: str, sid: str, despliegues_activos: set[str] | None = None) -> None:
    """Delete persistent record and managed artifacts; serialize against writers."""
    from . import workspace
    from .ia import sesiones
    workspace._id(pid)
    async with _lock:
        p = _db["projects"].get(pid)
        if not p or not sesiones.misma_instalacion((p.get("conexion") or {}).get("sesion"), sid):
            raise KeyError(pid)
        if p.get("status") == "eliminando" or (despliegues_activos is not None and pid in despliegues_activos):
            raise EliminacionOcupada("El proyecto ya está siendo eliminado o desplegado. Intenta de nuevo en un momento.")
        anterior = p.get("status")
        if anterior == "trabajando":
            p["pausa_solicitada"] = True
            p["investigacion_detener"] = True
        p["status"] = "eliminando"
        slugs = {k:v for k,v in _db["slugs"].items() if v == pid}
        try:
            from . import runtime_local
            await asyncio.to_thread(runtime_local.detener,pid)
            from . import runtime_multiservicio,runtime_docker
            await asyncio.to_thread(runtime_multiservicio.detener,pid,eliminar=True)
            await asyncio.to_thread(runtime_docker.detener,pid,True)
            # Drain pending copies before deleting the row, otherwise a delayed
            # upsert could recreate the project. Foreign keys cascade its events.
            if usa_supabase():
                if _pendientes:
                    await asyncio.gather(*list(_pendientes), return_exceptions=True)
                async with httpx.AsyncClient(timeout=20) as c:
                    r = await c.delete(f"{SUPABASE_URL}/rest/v1/projects",
                                       params={"id": f"eq.{pid}"}, headers=_cabeceras({"Prefer":"return=minimal"}))
                    r.raise_for_status()
                    r = await c.get(f"{SUPABASE_URL}/rest/v1/projects",
                                    params={"id":f"eq.{pid}","select":"id"}, headers=_cabeceras())
                    r.raise_for_status()
                    if r.json():
                        raise OSError("No se confirmó el borrado de la copia remota.")
            await asyncio.to_thread(workspace.eliminar, pid)
            _db["projects"].pop(pid)
            for slug in slugs:
                _db["slugs"].pop(slug, None)
            _save()
        except BaseException:
            p["status"] = anterior
            _db["projects"][pid] = p
            _db["slugs"].update(slugs)
            raise


async def mover_a_papelera(pid: str, sid: str, despliegues_activos: set[str] | None = None) -> None:
    """Soft-delete a project while keeping its document and workspace recoverable."""
    from .ia import sesiones
    async with _lock:
        p = _db["projects"].get(pid)
        if not p or p.get("eliminado_en") or not sesiones.misma_instalacion((p.get("conexion") or {}).get("sesion"), sid):
            raise KeyError(pid)
        if p.get("status") == "eliminando" or (despliegues_activos is not None and pid in despliegues_activos):
            raise EliminacionOcupada("El proyecto ya está siendo eliminado o desplegado. Intenta de nuevo en un momento.")
        if p.get("status") == "trabajando":
            p["pausa_solicitada"] = True
            p["investigacion_detener"] = True
        p["eliminado_en"] = datetime.now(timezone.utc).isoformat()
        p["estado_antes_de_papelera"] = "pausado" if p.get("status") == "trabajando" else p.get("status")
        await asyncio.to_thread(_save)
        _copiar(p)


async def restaurar_de_papelera(pid: str, sid: str) -> None:
    """Restore a soft-deleted project without recreating its ID or workspace."""
    from .ia import sesiones
    async with _lock:
        p = _db["projects"].get(pid)
        if not p or not p.get("eliminado_en") or not sesiones.misma_instalacion((p.get("conexion") or {}).get("sesion"), sid):
            raise KeyError(pid)
        estado = p.pop("estado_antes_de_papelera", None) or "error"
        p.pop("eliminado_en", None)
        p["status"] = estado
        _save()
        _copiar(p)

