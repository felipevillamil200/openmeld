"""Connection smoke endpoint: exact engine/model, real adapter dispatch and safe errors.
Transport responses are controlled; this suite does not spend provider quota.
"""
import os
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
with tempfile.TemporaryDirectory() as tmp:
    os.environ.update(OPENFORGE_LOCAL="1", OPENFORGE_DATA=str(Path(tmp)/"db.json"),
                      OPENFORGE_SESIONES=str(Path(tmp)/"sessions"),
                      OPENFORGE_CREDENTIAL_DIR=str(Path(tmp)/"vault"),
                      SUPABASE_URL="", SUPABASE_SERVICE_ROLE_KEY="")
    from app.main import app
    from app import ia, store, auth_github
    from app.ia import claves, diagnostico, modelos_disponibles as md
    from app.ia.proveedores import CLIS
    from app.ia.proveedores.base import ErrorEjecucionCLI

    # OAuth sessions, not the browser's arbitrary X-Sesion, now own credentials.
    sid = "github:123456"
    def fixture_usuario(token, github_id):
        auth_github.almacen.guardar(token, {
            "usuario": {"id": github_id}, "identidad": f"github:{github_id}",
            "expira": time.time()+120, "token": "fixture-only",
        })
        return {"X-Sesion": "probe_session_123456789", "Cookie": f"{auth_github.COOKIE}={token}"}
    headers = fixture_usuario("fixture-session-a", "123456")
    foreign = fixture_usuario("fixture-session-b", "123457")
    secret = "private-fixture-secret-not-for-client"
    def probe(c, provider, model, h=headers):
        return c.post("/api/conexiones/" + provider + "/probar", headers=h, json={"modelo": model})

    with TestClient(app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000)) as c:
        with patch.object(claves, "probar", new=AsyncMock()):
            connected = c.post("/api/conexiones/api-key/openai", headers=headers,
                               json={"clave":secret,"modelo":"old-model","recordar":False})
            assert connected.status_code == 200, connected.text
        cred = claves.obtener(sid, "openai")
        assert cred and cred.modelo == "old-model"
        own = next(x for x in c.get("/api/conexiones/api-key",headers=headers).json() if x["id"]=="openai")
        other = next(x for x in c.get("/api/conexiones/api-key",headers=foreign).json() if x["id"]=="openai")
        assert own["conectado"] and own["modelo"]=="old-model" and not other["conectado"]
        assert secret not in str(own)
        with patch.object(md, "validar", new=AsyncMock()), patch.object(claves, "ejecutar", new=AsyncMock(return_value=(claves.Prueba(ok=True), 7, 3))) as run:
            r = probe(c, "api-openai", "selected-model")
            assert r.status_code == 200, r.text
            assert r.json() == {"ok":True, "modelo":"selected-model", "entrada":7, "salida":3}
            assert run.call_args.args[0].modelo == "selected-model"
            assert cred.modelo == "old-model"
            assert probe(c, "api-openai", "selected-model", foreign).status_code == 409
            assert probe(c, "api-openai", "selected-model", {**headers,"Origin":"https://example.com"}).status_code == 403
            assert run.await_count == 1
            run.side_effect = diagnostico.ErrorConexion(("cuota",secret))
            r = probe(c, "api-openai", "selected-model")
            assert r.status_code == 409 and "cuota" in r.text and secret not in r.text
        with patch.object(ia.llm_locales, "estructurado", new=AsyncMock(return_value=(claves.Prueba(ok=True),4,2))) as run:
            r = probe(c, "local-ollama", "local-model")
            assert r.status_code == 200 and r.json()["entrada"] == 4
            assert run.call_args.args[:2] == ("local-ollama","local-model")
            run.side_effect = diagnostico.ErrorConexion(("memoria",))
            r = probe(c, "local-ollama", "local-model")
            assert r.status_code == 409 and "memoria" in r.text
        p = CLIS["antigravity"]
        with patch.object(p,"compatible_local",return_value=True), patch.object(p,"conectado",new=AsyncMock(return_value=True)), patch.object(p,"bloqueo_ejecucion",new=AsyncMock(return_value=None)), patch.object(p,"revision_conexion",new=AsyncMock(return_value="revision-qa")), patch.object(md,"validar",new=AsyncMock()), patch.object(p,"estructurado",new=AsyncMock(return_value=(claves.Prueba(ok=True),6,2))) as run:
            r = probe(c,"antigravity","gemini-4-hydrogen-medium")
            assert r.status_code == 200, r.text
            assert run.call_args.kwargs["modelo"] == "gemini-4-hydrogen-medium"
            run.side_effect = ErrorEjecucionCLI(("autenticacion",))
            r = probe(c,"antigravity","gemini-4-hydrogen-medium")
            assert r.status_code == 409 and "autorizada" in r.text
            run.side_effect = None
            run.return_value = (claves.Prueba(ok=False),1,1)
            assert probe(c,"antigravity","gemini-4-hydrogen-medium").status_code == 409
    print("PASS: API, local and CLI smoke, exact model, no fallback, error redaction and authorization")
