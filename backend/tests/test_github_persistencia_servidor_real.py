"""Full-stack local persistence regression: real Uvicorn processes and Chromium.

The OAuth provider is controlled; Chromium cookies, SQLite and Windows DPAPI
are real. Uses an isolated browser profile and temp data; never accesses the
user's browser, GitHub account, native CLI credentials or projects.
"""
from __future__ import annotations

import json
import os
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
TOKEN = "fixture-only-no-real-github-token"


def serve(port: int):
    import httpx
    import uvicorn

    # Exactly the direct Uvicorn arguments supported by the development docs.
    sys.argv = ["uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)]
    from app.main import app
    from app import auth_github as auth
    assert auth.almacen.persistente(), "Local startup failed to select SQLite + DPAPI"

    def provider(request):
        if request.url.path == "/login/device/code":
            return httpx.Response(200, json={"device_code": "fixture-provider-code", "user_code": "TEST-CODE", "interval": 5})
        if request.url.path == "/login/oauth/access_token":
            return httpx.Response(200, json={"access_token": TOKEN})
        assert request.url.host == "api.github.com" and request.url.path == "/user"
        assert request.headers.get("Authorization") == "Bearer " + TOKEN
        return httpx.Response(200, json={"id": 123456789, "login": "fixture-persistence"})

    # Patch only the GitHub auth module, not HTTP libraries in the rest of app.
    auth.httpx = SimpleNamespace(
        AsyncClient=lambda **kw: httpx.AsyncClient(transport=httpx.MockTransport(provider), **kw),
        HTTPError=httpx.HTTPError,
    )
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="error", lifespan="off")


def run():
    if sys.platform != "win32":
        print("SKIP: actual Windows DPAPI required")
        return
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory(prefix="openmeld-browser-restart-") as d:
        directory = Path(d)
        db = directory / "auth.sqlite3"
        env = os.environ.copy()
        env.pop("OPENFORGE_LOCAL", None)
        env.pop("UVICORN_HOST", None)
        env.update(
            PYTHON_DOTENV_DISABLED="1", OPENFORGE_MOCK="1", GITHUB_CLIENT_ID="fixture-only",
            GITHUB_TOKEN="", OPENAI_API_KEY="", ANTHROPIC_API_KEY="", GEMINI_API_KEY="",
            SUPABASE_URL="", SUPABASE_SERVICE_ROLE_KEY="",
            OPENMELD_GITHUB_SESSION_DB=str(db), OPENFORGE_DATA=str(directory / "projects.json"),
            OPENFORGE_SESIONES=str(directory / "sessions"), OPENFORGE_CREDENTIAL_DIR=str(directory / "vault"),
            OPENFORGE_IDENTITY_DB=str(directory / "identity.sqlite3"),
        )
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        base = f"http://127.0.0.1:{port}"
        session_path = "/api/auth/github/me"
        process = None

        def start():
            nonlocal process
            process = subprocess.Popen([sys.executable, __file__, "--serve", str(port)],
                                       env=env, cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for _ in range(100):
                if process.poll() is not None:
                    raise RuntimeError("Isolated backend exited unexpectedly")
                try:
                    with urllib.request.urlopen(base + session_path, timeout=1) as r:
                        data = json.load(r)
                    assert data["persistencia"] == "cifrada"
                    return
                except (OSError, ValueError):
                    time.sleep(.2)
            raise RuntimeError("Isolated backend did not start")

        def stop():
            nonlocal process
            if process and process.poll() is None:
                process.terminate()
                process.wait(timeout=10)
            process = None

        def count():
            from contextlib import closing
            with closing(sqlite3.connect(db)) as conn:
                return conn.execute("SELECT COUNT(*) FROM github_sessions").fetchone()[0]

        def open_profile(p):
            kwargs = dict(user_data_dir=str(directory / "browser-profile"), headless=True)
            try:
                return p.chromium.launch_persistent_context(**kwargs)
            except Exception:
                return p.chromium.launch_persistent_context(channel="chrome", **kwargs)

        try:
            start()
            with sync_playwright() as p:
                context = open_profile(p)
                try:
                    page = context.new_page()
                    page.goto(base + session_path)
                    result = page.evaluate("""async () => {
                        const start = await fetch('/api/auth/github/start', {credentials:'include'});
                        const data = await start.json();
                        const poll = await fetch('/api/auth/github/poll', {
                            method:'POST', credentials:'include', headers:{'Content-Type':'application/json'},
                            body:JSON.stringify({device_code:data.device_code})
                        });
                        // This used to set OPENFORGE_LOCAL during the session.
                        const ia = await fetch('/api/conexiones/api-key', {credentials:'include'});
                        const me = await (await fetch('/api/auth/github/me', {credentials:'include'})).json();
                        return {poll:poll.status, ia:ia.status, authenticated:me.autenticado, mode:me.persistencia};
                    }""")
                    assert result == {"poll": 200, "ia": 200, "authenticated": True, "mode": "cifrada"}, result
                    assert count() == 1 and TOKEN.encode() not in db.read_bytes()
                    page.reload()
                    assert json.loads(page.locator("body").inner_text())["autenticado"]
                finally:
                    context.close()
                print("PASS real Chromium: login and reload, one encrypted SQLite session", flush=True)
                old_pid = process.pid
                stop()
                start()
                assert process.pid != old_pid
                context = open_profile(p)
                try:
                    page = context.new_page()
                    page.goto(base + session_path)
                    data = json.loads(page.locator("body").inner_text())
                    assert data["autenticado"] and data["login"] == "fixture-persistence", data
                    assert count() == 1
                    print("PASS closed/reopened Chromium + independent Uvicorn process: same session", flush=True)
                    result = page.evaluate("""async () => {
                        const out = await fetch('/api/auth/github/logout', {method:'POST', credentials:'include'});
                        const me = await (await fetch('/api/auth/github/me', {credentials:'include'})).json();
                        return {logout:out.ok, auth:me.autenticado};
                    }""")
                    assert result == {"logout": True, "auth": False} and count() == 0, result
                    print("PASS explicit logout deletes persistent session", flush=True)
                finally:
                    context.close()
        finally:
            stop()


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--serve":
        serve(int(sys.argv[2]))
    else:
        run()
