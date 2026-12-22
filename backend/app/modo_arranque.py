"""Resolve local mode once, before imports choose storage and native adapters.

A normal direct Uvicorn developer launch binds loopback unless --host says
otherwise. The desktop/launcher already explicitly set OPENFORGE_LOCAL=1.
Never turn local mode on from an HTTP request or a client-supplied Host header.
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


def configurar() -> None:
    if "OPENFORGE_LOCAL" in os.environ:
        return
    args = sys.argv[1:]
    if "app.main:app" not in args:
        return
    if any(a == "--uds" or a == "--fd" or a.startswith(("--uds=", "--fd=")) for a in args):
        return
    host = os.environ.get("UVICORN_HOST", "127.0.0.1")
    for i, arg in enumerate(args):
        if arg == "--host" and i + 1 < len(args):
            host = args[i + 1]
        elif arg.startswith("--host="):
            host = arg.split("=", 1)[1]
    # Local workstation auto-mode. Hosted deployments must explicitly opt in.
    if sys.platform != "win32" or host not in ("127.0.0.1", "::1", "localhost"):
        return
    os.environ["OPENFORGE_LOCAL"] = "1"
    # Use a stable per-user store for local development. The repository data
    # directory may contain fixtures and can be replaced by a checkout/reload.
    # Migrate it only once, without overwriting an existing user store.
    data = Path(__file__).resolve().parents[1] / "data"
    estable = Path.home() / ".openmeld"
    estable.mkdir(parents=True, exist_ok=True)
    for env, nombre in (("OPENFORGE_DATA", "db.json"), ("OPENFORGE_IDENTITY_DB", "identity.sqlite3")):
        if env in os.environ:
            continue
        destino = estable / nombre
        candidato = data / nombre
        if not destino.exists() and candidato.is_file():
            shutil.copy2(candidato, destino)
        os.environ[env] = str(destino)
