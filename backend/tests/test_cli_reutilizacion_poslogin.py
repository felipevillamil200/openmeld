"""Local OAuth-only automatic CLI reuse; opt-out remains effective across logins."""
import os
import sys
import tempfile
import time
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
with tempfile.TemporaryDirectory() as directory:
    d=Path(directory)
    os.environ.update(OPENFORGE_LOCAL="1",OPENFORGE_SESIONES=str(d/"sessions"),
                      OPENFORGE_IDENTITY_DB=str(d/"identity.sqlite3"),OPENFORGE_DATA=str(d/"db.json"),
                      OPENFORGE_CREDENTIAL_DIR=str(d/"vault"),GITHUB_CLIENT_ID="fixture",
                      SUPABASE_URL="",SUPABASE_SERVICE_ROLE_KEY="")
    from app.main import app
    from app import auth_github
    from app.ia import sesiones
    from app.ia.proveedores import CLIS
    def headers(id, cookie):
        auth_github.almacen.guardar(cookie, {"usuario":{"id":id},"identidad":f"github:{id}","token":"fixture","expira":time.time()+600})
        return {"Cookie":f"{auth_github.COOKIE}={cookie}","X-Sesion":"fixture_session_123456789"}
    h=headers("12345","native-a")
    h2=headers("12345","native-b")
    other=headers("12346","native-other")
    with TestClient(app,base_url="http://127.0.0.1:8000",client=("127.0.0.1",50000)) as c, ExitStack() as stack:
        methods={}
        delete={}
        for id in ("codex","antigravity"):
            p=CLIS[id]
            stack.enter_context(patch.object(p,"compatible_local",return_value=True))
            stack.enter_context(patch.object(p,"disponible",return_value=True))
            methods[id]=stack.enter_context(patch.object(p,"reutilizar_nativa",new=AsyncMock(return_value={"conectado":True})))
            delete[id]=stack.enter_context(patch.object(p,"desconectar",new=AsyncMock()))
            stack.enter_context(patch.object(p,"iniciar",new=AsyncMock(return_value={"conectado":True})))
        route="/api/conexiones/reutilizar-locales"
        assert c.post(route).status_code==401
        assert c.post(route,headers={**h,"Origin":"https://evil.invalid"}).status_code==403
        assert not any(x.await_count for x in methods.values())
        res=c.post(route,headers=h); assert res.status_code==200 and all(row["conectado"] for row in res.json()),res.text
        for id in methods: methods[id].assert_awaited_once_with("github:12345")
        assert c.delete("/api/conexiones/codex",headers=h).status_code==200
        assert not sesiones.auto_cli_permitida("github:12345","codex")
        assert sesiones.auto_cli_permitida("github:12346","codex")
        res=c.post(route,headers=h2).json()
        assert res[0]["estado"]=="desvinculada" and res[1]["conectado"]
        assert methods["codex"].await_count==1
        assert c.post(route,headers=other).json()[0]["conectado"]
        assert c.post("/api/conexiones/codex/iniciar?solo_nativa=true",headers=h2).status_code==200
        assert sesiones.auto_cli_permitida("github:12345","codex")
        assert c.post(route,headers=h2).json()[0]["conectado"]
        methods["codex"].side_effect=RuntimeError("fixture")
        rr=c.post(route,headers=h2).json()
        assert rr[0]["estado"]=="no_verificado" and rr[1]["conectado"]
    print("Automatic native reuse: authenticated loopback only, both CLI adapters, relogin, opt-out, explicit reuse, and failure isolation OK.")
