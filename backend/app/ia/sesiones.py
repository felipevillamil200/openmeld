"""Sesiones de conexión de IA: un HOME aislado por (sesión, proveedor).

Nada de esto va a git ni a la BD. Las credenciales viven solo en disco efímero.
"""
from __future__ import annotations

import os
import secrets
import re
import shutil
import sqlite3
import tempfile
import time
from pathlib import Path

RAIZ = Path(
    os.getenv("OPENFORGE_SESIONES") or (Path(tempfile.gettempdir()) / "openforge-sesiones")
).expanduser()
def _ttl() -> int:
    return int(os.getenv("OPENFORGE_SESION_TTL") or (30 * 24 * 3600 if os.getenv("OPENFORGE_LOCAL") == "1" else 2 * 3600))


TTL = _ttl()
MAX_SESIONES = int(os.getenv("OPENFORGE_MAX_SESIONES", "25"))
RE_SESION = re.compile(r"^[A-Za-z0-9_-]{16,64}$")

_ID_DB = Path(os.getenv("OPENFORGE_IDENTITY_DB") or (
    Path.home() / ".openmeld" / "identity.sqlite3"
    if os.getenv("OPENFORGE_LOCAL") == "1"
    else Path(__file__).resolve().parents[2] / "data" / "identity.sqlite3"
))
_ID_CACHE: str | None = None


def identidad_instalacion() -> str:
    """Returns one stable local identity shared by all browsers on this installation."""
    global _ID_CACHE
    if _ID_CACHE:
        return _ID_CACHE
    _ID_DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(_ID_DB) as db:
        db.execute("CREATE TABLE IF NOT EXISTS installation_identity (id TEXT PRIMARY KEY)")
        row = db.execute("SELECT id FROM installation_identity LIMIT 1").fetchone()
        if row and RE_SESION.fullmatch(row[0]):
            _ID_CACHE = row[0]
        else:
            _ID_CACHE = secrets.token_urlsafe(24)
            db.execute("DELETE FROM installation_identity")
            db.execute("INSERT INTO installation_identity(id) VALUES (?)", (_ID_CACHE,))
            db.commit()
    db.close()
    return _ID_CACHE


def id_sesion(sid: str | None) -> str:
    """Use the installation identity locally; retain browser sessions for hosted deployments."""
    sid = validar_id(sid or "")
    if os.getenv("OPENFORGE_LOCAL") == "1":
        return identidad_instalacion()
    return sid


def misma_instalacion(a: str | None, b: str | None) -> bool:
    if a == b:
        return True
    return os.getenv("OPENFORGE_LOCAL") == "1" and bool(a) and bool(b)


def validar_id(sid: str) -> str:
    if not RE_SESION.match(sid or ""):
        raise ValueError("sesión inválida")
    return sid


def directorio_sesion(sid: str) -> Path:
    """Map only server-authenticated GitHub identities to a separate safe namespace.

    Browser headers continue to use validar_id, never this mapping.
    """
    if re.fullmatch(r"github:[0-9]{1,30}", sid or ""):
        return Path("github") / sid.split(":", 1)[1]
    return Path(validar_id(sid))


def auto_cli_permitida(sid: str, proveedor: str) -> bool:
    """Remember deliberate native CLI disconnections beyond temporary HOMEs."""
    directorio_sesion(sid)
    if proveedor not in ("codex", "antigravity"):
        return False
    _ID_DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(_ID_DB) as db:
        db.execute("CREATE TABLE IF NOT EXISTS cli_auto_preference (sid TEXT, provider TEXT, allowed INTEGER NOT NULL, PRIMARY KEY (sid, provider))")
        fila = db.execute("SELECT allowed FROM cli_auto_preference WHERE sid=? AND provider=?", (sid, proveedor)).fetchone()
    db.close()
    return fila is None or bool(fila[0])


def permitir_auto_cli(sid: str, proveedor: str, permitido: bool) -> None:
    directorio_sesion(sid)
    if proveedor not in ("codex", "antigravity"):
        return
    _ID_DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(_ID_DB) as db:
        db.execute("CREATE TABLE IF NOT EXISTS cli_auto_preference (sid TEXT, provider TEXT, allowed INTEGER NOT NULL, PRIMARY KEY (sid, provider))")
        db.execute("INSERT OR REPLACE INTO cli_auto_preference (sid, provider, allowed) VALUES (?, ?, ?)", (sid, proveedor, int(permitido)))
    db.close()


def home(sid: str, proveedor: str) -> Path:
    p = RAIZ / directorio_sesion(sid) / proveedor
    p.mkdir(parents=True, exist_ok=True, mode=0o700)
    return p


def entorno(sid: str, proveedor: str) -> dict:
    """Entorno mínimo para el hijo: no hereda claves del servidor."""
    from .proveedores.catalogo_cli import path_vigente
    h = home(sid, proveedor)
    return {
        "PATH": path_vigente(),
        "HOME": str(h),
        "LANG": "C.UTF-8",
        "TERM": "dumb",
        "NO_COLOR": "1",
        "CLAUDE_CONFIG_DIR": str(h / ".claude"),
        "CODEX_HOME": str(h / ".codex"),
        "XDG_CONFIG_HOME": str(h / ".config"),
        "XDG_DATA_HOME": str(h / ".local" / "share"),
        "XDG_CACHE_HOME": str(h / ".cache"),
        "NO_BROWSER": "true",
    }


def contar_sesiones() -> int:
    if not RAIZ.exists():
        return 0
    github = RAIZ / "github"
    locales = sum(1 for d in RAIZ.iterdir() if d.is_dir() and d != github)
    cuentas = sum(1 for d in github.iterdir() if d.is_dir()) if github.is_dir() else 0
    return locales + cuentas


def borrar(sid: str, proveedor: str | None = None) -> None:
    base = RAIZ / directorio_sesion(sid)
    p = base / proveedor if proveedor else base
    shutil.rmtree(p, ignore_errors=True)
    if proveedor and base.exists() and not any(base.iterdir()):
        shutil.rmtree(base, ignore_errors=True)


def limpiar_viejas() -> None:
    ahora = time.time()
    if not RAIZ.exists():
        return
    github = RAIZ / "github"
    directorios = [d for d in RAIZ.iterdir() if d != github]
    if github.is_dir():
        directorios.extend(github.iterdir())
    for d in directorios:
        try:
            if ahora - d.stat().st_mtime > _ttl():
                shutil.rmtree(d, ignore_errors=True)
        except OSError:
            pass


def tocar(sid: str, proveedor: str) -> None:
    """Actualiza mtime para que el TTL no borre sesiones activas."""
    h = home(sid, proveedor)
    ahora = time.time()
    os.utime(h, (ahora, ahora))
    os.utime(h.parent, (ahora, ahora))
