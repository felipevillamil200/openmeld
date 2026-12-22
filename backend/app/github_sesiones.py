"""Sesiones GitHub persistentes solo en Windows local; nunca tokens en claro.

Los otros entornos mantienen el comportamiento en memoria hasta disponer de
una bóveda adecuada. Un fallo de SQLite/DPAPI no degrada silenciosamente a RAM.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import time
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Any

from .ia import boveda

_MEMORIA: dict[str, dict[str, Any]] = {}
_FLUJOS: dict[str, dict[str, Any]] = {}
_MODO_PERSISTENTE: bool | None = None


class ErrorAlmacen(RuntimeError):
    pass


def persistente() -> bool:
    # Freeze the store at its first use, after startup has resolved the mode.
    # Changing an environment variable later must never move active sessions
    # between RAM and SQLite, or silently downgrade encrypted persistence.
    global _MODO_PERSISTENTE
    if _MODO_PERSISTENTE is None:
        _MODO_PERSISTENTE = boveda.disponible()
    return _MODO_PERSISTENTE


def ruta() -> Path:
    return Path(os.getenv("OPENMELD_GITHUB_SESSION_DB") or
                (boveda.carpeta() / "github-sessions.sqlite3")).expanduser()


def _hash(valor: str) -> str:
    return hashlib.sha256(valor.encode("utf-8")).hexdigest()


@contextmanager
def _db():
    try:
        archivo = ruta()
        archivo.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(archivo, timeout=3)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS github_sessions (
                sid_hash TEXT PRIMARY KEY,
                identidad_hash TEXT NOT NULL,
                expira REAL NOT NULL,
                datos BLOB NOT NULL
            )""")
            db.execute("CREATE INDEX IF NOT EXISTS github_sesion_identidad ON github_sessions(identidad_hash, expira)")
            db.execute("""CREATE TABLE IF NOT EXISTS github_flows (
                flow_hash TEXT PRIMARY KEY,
                expira REAL NOT NULL,
                datos BLOB NOT NULL
            )""")
            yield db
    except (OSError, sqlite3.Error, RuntimeError, ValueError) as exc:
        raise ErrorAlmacen("No se pudo acceder al almacenamiento seguro de GitHub.") from exc


def _decodificar(fila):
    sid_hash, identidad_hash, expira, datos = fila
    item = json.loads(boveda._dpapi(datos, False))
    if (item.pop("sid_hash", None) != sid_hash or
            _hash(item["identidad"]) != identidad_hash or item["expira"] != expira):
        raise ErrorAlmacen("La sesión almacenada no coincide con su registro.")
    return item


def guardar(sid: str, item: dict[str, Any], anterior: str | None = None,
            flujo: tuple[str, dict[str, Any]] | None = None) -> None:
    """Commit the encrypted session before issuing a browser cookie."""
    ahora = time.time()
    if not persistente():
        for clave, valor in list(_MEMORIA.items()):
            if valor["expira"] <= ahora:
                _MEMORIA.pop(clave, None)
        if anterior:
            _MEMORIA.pop(anterior, None)
        _MEMORIA[sid] = item
        if flujo:
            guardar_flujo(*flujo)
        return
    sid_hash = _hash(sid)
    with _db() as db:
        datos = boveda._dpapi(json.dumps({**item, "sid_hash": sid_hash}).encode("utf-8"), True)
        db.execute("DELETE FROM github_sessions WHERE expira <= ?", (ahora,))
        if anterior:
            db.execute("DELETE FROM github_sessions WHERE sid_hash = ?", (_hash(anterior),))
        db.execute("INSERT INTO github_sessions VALUES (?, ?, ?, ?)",
                   (sid_hash, _hash(item["identidad"]), item["expira"], datos))
        # Commit the completed flow and the new session together. A retry can
        # reissue the same cookie without exchanging the provider code again.
        if flujo:
            _guardar_flujo_db(db, *flujo)


def obtener(sid: str | None) -> dict[str, Any] | None:
    if not sid or len(sid) > 128:
        return None
    ahora = time.time()
    if not persistente():
        item = _MEMORIA.get(sid)
        if item and item["expira"] <= ahora:
            _MEMORIA.pop(sid, None)
            return None
        return item
    with _db() as db:
        clave = _hash(sid)
        fila = db.execute("SELECT sid_hash, identidad_hash, expira, datos FROM github_sessions WHERE sid_hash = ?", (clave,)).fetchone()
        if not fila:
            return None
        if fila[2] <= ahora:
            db.execute("DELETE FROM github_sessions WHERE sid_hash = ? AND expira <= ?", (clave, ahora))
            return None
        return _decodificar(fila)


def token_para_identidad(identidad: str | None) -> str | None:
    if not identidad:
        return None
    ahora = time.time()
    if not persistente():
        activos = [item for item in _MEMORIA.values()
                   if item["identidad"] == identidad and item["expira"] > ahora]
        return max(activos, key=lambda item: item["expira"])["token"] if activos else None
    with _db() as db:
        fila = db.execute("""SELECT sid_hash, identidad_hash, expira, datos FROM github_sessions
                            WHERE identidad_hash = ? AND expira > ? ORDER BY expira DESC LIMIT 1""",
                          (_hash(identidad), ahora)).fetchone()
        return _decodificar(fila)["token"] if fila else None


def borrar(sid: str | None) -> None:
    if not sid or len(sid) > 128:
        return
    if not persistente():
        _MEMORIA.pop(sid, None)
        return
    with _db() as db:
        db.execute("DELETE FROM github_sessions WHERE sid_hash = ?", (_hash(sid),))

def _guardar_flujo_db(db, flow: str, estado: dict[str, Any]) -> None:
    clave = _hash(flow)
    datos = boveda._dpapi(json.dumps({**estado, "flow_hash": clave}).encode("utf-8"), True)
    db.execute("DELETE FROM github_flows WHERE expira <= ?", (time.time(),))
    db.execute("INSERT OR REPLACE INTO github_flows VALUES (?, ?, ?)", (clave, estado["expira"], datos))


def guardar_flujo(flow: str, estado: dict[str, Any]) -> None:
    if not persistente():
        for clave, valor in list(_FLUJOS.items()):
            if valor["expira"] <= time.time():
                _FLUJOS.pop(clave, None)
        _FLUJOS[flow] = dict(estado)
        return
    with _db() as db:
        _guardar_flujo_db(db, flow, estado)


def obtener_flujo(flow: str | None) -> dict[str, Any] | None:
    if not flow or len(flow) > 128:
        return None
    ahora = time.time()
    if not persistente():
        estado = _FLUJOS.get(flow)
        if estado is None or estado["expira"] <= ahora:
            _FLUJOS.pop(flow, None)
            return None
        return dict(estado)
    with _db() as db:
        clave = _hash(flow)
        fila = db.execute("SELECT expira, datos FROM github_flows WHERE flow_hash=?", (clave,)).fetchone()
        if fila is None:
            return None
        if fila[0] <= ahora:
            db.execute("DELETE FROM github_flows WHERE flow_hash=?", (clave,))
            return None
        estado = json.loads(boveda._dpapi(fila[1], False))
        if estado.pop("flow_hash", None) != clave or estado["expira"] != fila[0]:
            raise ErrorAlmacen("El intento de autorización no coincide con su registro.")
        return estado


def borrar_flujo(flow: str | None) -> None:
    if not flow or len(flow) > 128:
        return
    if not persistente():
        _FLUJOS.pop(flow, None)
        return
    with _db() as db:
        db.execute("DELETE FROM github_flows WHERE flow_hash=?", (_hash(flow),))




def identidades_activas() -> list[dict[str, Any]]:
    """Return active GitHub identities without exposing access tokens."""
    ahora = time.time()
    resultados: list[dict[str, Any]] = []
    vistos: set[str] = set()
    if not persistente():
        items = list(_MEMORIA.values())
    else:
        with _db() as db:
            filas = db.execute(
                "SELECT sid_hash, identidad_hash, expira, datos FROM github_sessions WHERE expira > ? ORDER BY expira DESC",
                (ahora,),
            ).fetchall()
        items = []
        for fila in filas:
            try:
                items.append(_decodificar(fila))
            except (ErrorAlmacen, ValueError, KeyError, TypeError):
                continue
    for item in items:
        if item.get("expira", 0) <= ahora or item.get("identidad") in vistos:
            continue
        identidad = item.get("identidad")
        usuario = item.get("usuario") or {}
        if not isinstance(identidad, str) or not isinstance(usuario, dict):
            continue
        vistos.add(identidad)
        resultados.append({
            "identidad": identidad,
            "login": usuario.get("login"),
            "github_id": usuario.get("id"),
            "expira": item.get("expira"),
        })
    return resultados
