"""Opt-in live Windows QA: authenticated discovery, model catalogue and one probe per native CLI.
OAuth identity is a fixture; CLI auth and inference are real. No provider logout or
terminal login, no project creation, and all OpenMeld metadata is isolated.
"""
import os
import sys
import tempfile
import time
from pathlib import Path

if sys.argv[1:] != ["--real"]:
    sys.exit("Explicit authorization required: --real")

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
with tempfile.TemporaryDirectory(prefix="openmeld-cli-qa-", ignore_cleanup_errors=True) as directory:
    d = Path(directory)
    os.environ.update(OPENFORGE_LOCAL="1", OPENFORGE_MOCK="0", OPENFORGE_DATA=str(d/"db.json"),
                      OPENFORGE_SESIONES=str(d/"sessions"), OPENFORGE_IDENTITY_DB=str(d/"identity.sqlite3"),
                      OPENFORGE_CREDENTIAL_DIR=str(d/"vault"), GITHUB_CLIENT_ID="fixture-only",
                      SUPABASE_URL="", SUPABASE_SERVICE_ROLE_KEY="")
    from app.main import app
    from app import auth_github
    from fastapi.testclient import TestClient

    owner = "999999999999999999"
    def login(cookie):
        auth_github.almacen.guardar(cookie, {"usuario":{"id":owner,"login":"qa-native"},
            "identidad":f"github:{owner}","token":"fixture-not-for-network","expira":time.time()+1800})
        auth_github._VERIFICADAS[cookie] = time.monotonic()+300  # Do not send the synthetic token to GitHub.
        return {"Cookie":f"{auth_github.COOKIE}={cookie}","X-Sesion":"qa_native_cli_123456789"}
    headers = login("fixture-native-qa-a")
    failures = []
    with TestClient(app,base_url="http://127.0.0.1:8000",client=("127.0.0.1",50000)) as c:
        assert c.get("/api/auth/github/me",headers=headers).json()["autenticado"]
        assert c.post("/api/conexiones/reutilizar-locales").status_code == 401
        print("CHECK POST-LOGIN REUSE", flush=True)
        r = c.post("/api/conexiones/reutilizar-locales",headers=headers)
        print("REUSE", r.status_code, r.json(), flush=True)
        assert r.status_code == 200
        rows = c.get("/api/conexiones",headers=headers)
        inventory = {x["id"]:x for x in rows.json()}
        for name in ("codex","antigravity"):
            p = inventory.get(name,{})
            print("INVENTORY",name,{k:p.get(k) for k in ("instalado","disponible","conectado","cuenta_compartida","bloqueo_ejecucion","estado_consulta")},flush=True)
            if not p.get("conectado") or not p.get("disponible") or p.get("bloqueo_ejecucion"):
                failures.append(name+" not executable"); continue
            cat = c.get(f"/api/conexiones/{name}/modelos?forzar=false",headers=headers)
            data=cat.json()
            available = [m for m in data.get("modelos",[]) if not m.get("bloqueo")]
            current = next((m for m in available if m["id"]==data.get("actual")),None)
            model = (current or (available[0] if available else {})).get("id")
            print("CATALOG",name,cat.status_code,data.get("estado"),"available",len(available),"selected",model,flush=True)
            if cat.status_code != 200 or data.get("estado") != "listado" or not model:
                failures.append(name+" no verified model"); continue
            print("REAL PROBE",name,model,flush=True)
            probe = c.post(f"/api/conexiones/{name}/probar",headers=headers,json={"modelo":model})
            body=probe.json()
            print("PROBE",name,probe.status_code,{k:body.get(k) for k in ("ok","modelo","entrada","salida","detail") if k in body},flush=True)
            if probe.status_code!=200 or not body.get("ok") or body.get("modelo")!=model:
                failures.append(name+" model probe failed")
        # A different OAuth cookie for the same GitHub account must reuse both.
        headers2 = login("fixture-native-qa-b")
        again = c.post("/api/conexiones/reutilizar-locales",headers=headers2)
        print("RELOGIN",again.status_code,again.json(),flush=True)
        if again.status_code!=200 or not all(row.get("conectado") for row in again.json()):
            failures.append("automatic reuse on relogin failed")
    if failures:
        print("FAIL",failures,flush=True)
        sys.exit(1)
    print("PASS: both real native CLIs, catalogues, exact model probes and relogin",flush=True)
