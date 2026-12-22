"""Regression: direct Windows launch and recovery of a granted OAuth device flow.

All GitHub HTTP is controlled; DPAPI and SQLite are real. No user's tokens,
projects, credentials or provider quota are accessed.
"""
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import modo_arranque


def run():
    if sys.platform != "win32":
        print("SKIP: Windows DPAPI required")
        return
    with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {
        "OPENMELD_GITHUB_SESSION_DB": str(Path(d) / "flow.sqlite3"),
        "GITHUB_CLIENT_ID": "fixture",
    }), patch.object(sys, "argv", ["uvicorn", "app.main:app", "--reload", "--port", "8000"]):
        os.environ.pop("OPENFORGE_LOCAL", None)
        os.environ.pop("UVICORN_HOST", None)
        modo_arranque.configurar()
        assert os.environ["OPENFORGE_LOCAL"] == "1"
        from app import auth_github as a
        assert a.almacen.persistente()
        # A later mode mutation cannot silently switch the authentication store.
        with patch.dict(os.environ, {"OPENFORGE_LOCAL": "0"}):
            assert a.almacen.persistente()
        real = httpx.AsyncClient
        state = {"profile_status": 503, "exchanges": 0}

        def provider(request):
            if request.url.path == "/login/device/code":
                return httpx.Response(200, json={"device_code": "provider-secret-only", "user_code": "TEST-CODE", "interval": 5})
            if request.url.path == "/login/oauth/access_token":
                state["exchanges"] += 1
                assert state["exchanges"] == 1
                return httpx.Response(200, json={"access_token": "test-token-not-real"})
            assert request.url.path == "/user"
            return httpx.Response(state["profile_status"], json={"id": 12345, "login": "fixture"} if state["profile_status"] == 200 else {})

        app = FastAPI()
        app.include_router(a.router)
        with patch.object(a.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(provider), **kw)), TestClient(app, base_url="http://localhost:5173") as c:
            r = c.get("/api/auth/github/start")
            flow = r.json()["device_code"]
            assert r.status_code == 200 and flow != "provider-secret-only"
            assert c.get("/api/auth/github/pending").json()["device_code"] == flow
            with TestClient(app, base_url="http://localhost:5173") as other:
                assert other.post("/api/auth/github/poll", json={"device_code": flow}).status_code == 403
            r = c.post("/api/auth/github/poll", json={"device_code": flow})
            assert r.json()["estado"] == "pendiente" and state["exchanges"] == 1
            pending = a.almacen.obtener_flujo(flow)
            assert pending["token"] == "test-token-not-real"
            pending["siguiente"] = 0
            a.almacen.guardar_flujo(flow, pending)
            # Empty process-only objects; the granted token remains encrypted.
            a._LOCKS.clear()
            a._VERIFICADAS.clear()
            a.almacen._FLUJOS.clear()
            a.almacen._MEMORIA.clear()
            state["profile_status"] = 200
            assert c.get("/api/auth/github/pending").json()["completando"]
            r = c.post("/api/auth/github/poll", json={"device_code": flow})
            assert r.status_code == 200 and r.json()["autenticado"]
            sid = c.cookies[a.COOKIE]
            assert state["exchanges"] == 1
            assert a.almacen.obtener_flujo(flow).get("token") is None
            # Lost Set-Cookie response: safely reissue exactly the same session.
            c.cookies.delete(a.COOKIE)
            assert not c.get("/api/auth/github/me").json()["autenticado"]
            assert c.post("/api/auth/github/poll", json={"device_code": flow}).json()["autenticado"]
            assert c.cookies[a.COOKIE] == sid
            assert c.get("/api/auth/github/me").json()["autenticado"]
            assert c.get("/api/auth/github/me").json()["persistencia"] == "cifrada"
            assert c.post("/api/auth/github/logout").status_code == 200
            assert c.get("/api/auth/github/pending").json()["estado"] == "ninguno"
            assert a.almacen.obtener(sid) is None
            assert not c.get("/api/auth/github/me").json()["autenticado"]
        for file in Path(d).iterdir():
            assert b"provider-secret-only" not in file.read_bytes()
            assert b"test-token-not-real" not in file.read_bytes()
            assert flow.encode() not in file.read_bytes() and sid.encode() not in file.read_bytes()
    with patch.dict(os.environ, {}, clear=True), patch.object(sys, "argv", ["uvicorn", "app.main:app", "--host", "0.0.0.0"]):
        modo_arranque.configurar()
        assert "OPENFORGE_LOCAL" not in os.environ
    with patch.dict(os.environ, {"OPENFORGE_LOCAL": "0"}, clear=True), patch.object(sys, "argv", ["uvicorn", "app.main:app"]):
        modo_arranque.configurar()
        assert os.environ["OPENFORGE_LOCAL"] == "0"
    print("PASS startup mode, recoverable grant, lost cookie delivery, logout and no plaintext")


if __name__ == "__main__":
    run()
