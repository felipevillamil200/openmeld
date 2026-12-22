"""Real SQLite + Windows DPAPI, controlled GitHub HTTP, independent Python process."""
from __future__ import annotations

import json
import os
import secrets
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.update(OPENFORGE_LOCAL="1", GITHUB_CLIENT_ID="fixture-only")
from app import auth_github as auth
from app import github_sesiones as almacen

TOKEN_A = "synthetic-github-token-A-never-real"
TOKEN_B = "synthetic-github-token-B-never-real"
USERS = {TOKEN_A: {"id": 12345, "login": "fixture-a"},
         TOKEN_B: {"id": 12346, "login": "fixture-b"}}
remote = {"status": 200}
AsyncClient = httpx.AsyncClient


def github(request):
    # Explicit fixture transport: no outbound network or real account.
    if request.url.path == "/login/device/code":
        return httpx.Response(200, json={"device_code": "synthetic-device-code", "user_code": "TEST-CODE", "interval": 5})
    if request.url.path == "/login/oauth/access_token":
        return httpx.Response(200, json={"access_token": TOKEN_A})
    assert request.url.host == "api.github.com" and request.url.path == "/user"
    token = request.headers["Authorization"].removeprefix("Bearer ")
    assert token in USERS
    if remote["status"] != 200:
        return httpx.Response(remote["status"], json={"message": "fixture"})
    return httpx.Response(200, json=USERS[token])


def app():
    api = FastAPI()
    api.include_router(auth.router)

    @api.post("/fixture/login-b")
    async def login_b(request: Request):
        return await auth._crear_sesion(request, TOKEN_B)
    return api


def client():
    return TestClient(app(), base_url="http://localhost:5173")


def stub():
    return patch.object(auth.httpx, "AsyncClient",
                        side_effect=lambda **kw: AsyncClient(transport=httpx.MockTransport(github), **kw))


def cookie(sid):
    return {"Cookie": f"{auth.COOKIE}={sid}"}


def child():
    sid = sys.stdin.read().strip()
    assert not auth._VERIFICADAS
    assert not almacen._MEMORIA
    with stub(), client() as c:
        r = c.get("/api/auth/github/me", headers=cookie(sid))
        assert r.status_code == 200 and r.json()["login"] == "fixture-a", r.text
        assert auth.token_para_sid("github:12345") == TOKEN_A
        assert TOKEN_A not in r.text
        assert r.headers["cache-control"] == "no-store"
    print("PASS independent process: persisted identity and token recovered")


def run():
    if not almacen.persistente():
        print("SKIP: actual Windows local DPAPI required")
        return
    with tempfile.TemporaryDirectory(prefix="openmeld-oauth-qa-") as directory:
        db = Path(directory) / "sessions.sqlite3"
        os.environ["OPENMELD_GITHUB_SESSION_DB"] = str(db)
        with stub(), client() as c:
            assert not c.get("/api/auth/github/me").json()["autenticado"]
            start = c.get("/api/auth/github/start")
            assert start.status_code == 200
            response = c.post("/api/auth/github/poll", json={"device_code": start.json()["device_code"]})
            assert response.status_code == 200 and response.json()["login"] == "fixture-a"
            sid = c.cookies[auth.COOKIE]
            header = response.headers["set-cookie"].lower()
            assert "httponly" in header and "samesite=lax" in header and "max-age=2592000" in header
            assert TOKEN_A not in response.text and TOKEN_A not in response.headers["set-cookie"]
            assert c.get("/api/auth/github/me").json()["autenticado"]
        assert db.is_file()
        # The parent session must not depend on a shared Python object.
        assert not almacen._MEMORIA
        for file in db.parent.iterdir():
            assert TOKEN_A.encode() not in file.read_bytes()
            assert sid.encode() not in file.read_bytes()
        r = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--restart"],
                           input=sid, text=True, capture_output=True, timeout=30)
        assert r.returncode == 0, r.stderr
        print(r.stdout.strip())

        with stub(), client() as c:
            assert not c.get("/api/auth/github/me", headers=cookie(secrets.token_urlsafe(32))).json()["autenticado"]
            r = c.post("/fixture/login-b")
            assert r.status_code == 200 and r.json()["login"] == "fixture-b"
            sid_b = c.cookies[auth.COOKIE]
            assert sid_b != sid
            assert auth.token_para_sid("github:12345") == TOKEN_A
            assert auth.token_para_sid("github:12346") == TOKEN_B
            c.cookies.clear()
            assert c.get("/api/auth/github/me", headers=cookie(sid)).json()["login"] == "fixture-a"

            # Replacing the process-local verification cache simulates the next launch.
            auth._VERIFICADAS.clear()
            remote["status"] = 503
            assert c.get("/api/auth/github/me", headers=cookie(sid)).json()["autenticado"]
            assert auth.token_para_sid("github:12345") == TOKEN_A
            remote["status"] = 200
            # Storage failure is not reported as logout / no cookie deletion.
            with patch.object(almacen, "ruta", return_value=db.parent):
                assert c.get("/api/auth/github/me", headers=cookie(sid)).status_code == 503
                bad = c.post("/api/auth/github/logout", headers=cookie(sid))
                assert bad.status_code == 503 and "set-cookie" not in bad.headers
            assert c.get("/api/auth/github/me", headers=cookie(sid)).json()["autenticado"]
            # Logout only deletes the presented session, and replay fails.
            r = c.post("/api/auth/github/logout", headers=cookie(sid))
            assert r.status_code == 200 and "max-age=0" in r.headers["set-cookie"].lower()
            assert not c.get("/api/auth/github/me", headers=cookie(sid)).json()["autenticado"]
            assert auth.token_para_sid("github:12345") is None
            assert c.get("/api/auth/github/me", headers=cookie(sid_b)).json()["login"] == "fixture-b"
            auth._VERIFICADAS.clear()
            remote["status"] = 401
            assert not c.get("/api/auth/github/me", headers=cookie(sid_b)).json()["autenticado"]
            assert auth.token_para_sid("github:12346") is None
            remote["status"] = 200
            expired = secrets.token_urlsafe(32)
            almacen.guardar(expired, {"usuario": USERS[TOKEN_A] | {"id": "12345"},
                                      "token": TOKEN_A, "identidad": "github:12345", "expira": time.time()-1})
            assert not c.get("/api/auth/github/me", headers=cookie(expired)).json()["autenticado"]
            assert auth.token_para_sid("github:12345") is None
        print("PASS: actual DPAPI encryption, restart, cookie, identity isolation, temporary failure, expiry, revocation and logout")


if __name__ == "__main__":
    if sys.argv[1:] == ["--restart"]:
        child()
    else:
        run()
