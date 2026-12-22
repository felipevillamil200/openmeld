"""Controlled browser tests: no network inference or OAuth secrets."""
import os
from playwright.sync_api import sync_playwright, expect

URL = os.getenv("OPENMELD_TEST_URL", "http://localhost:5173/inicio")
model = {"id": "qwen-fixture", "nombre": "Qwen fixture", "cargado": True, "disponible": True}
base_local = {"id": "local-lmstudio", "nombre": "LM Studio", "instalado": True, "version": "fixture"}
cli = {"id": "codex", "nombre": "Codex", "instalado": True, "conectado": True, "disponible": True, "estado_consulta": "verificado", "riesgo": "medio"}
api = {"id": "openai", "nombre": "OpenAI", "conectado": True, "modelo": "api-fixture", "recordar": True, "estado_consulta": "verificado", "guardado_disponible": True}
catalog = {"estado": "listado", "actual": "cli-fixture", "fuente": "fixture", "modelos": [{"id": "cli-fixture", "nombre": "CLI fixture"}]}

with sync_playwright() as p:
    try:
        browser = p.chromium.launch()
    except Exception:
        browser = p.chromium.launch(channel="chrome")
    for case in ("local", "cli", "api", "none", "offline", "configure-api", "native-cli", "auto-native-cli"):
        for width in (1440, 390) if case == "local" else (1440,):
            page = browser.new_page(viewport={"width": width, "height": 900})
            state = {"auth": False, "local": case == "local", "api": case=="api", "native_linked":False, "auto_linked":False}
            calls = []
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            def response(route, body, label):
                calls.append(label)
                route.fulfill(json=body)
            def inventory(route):
                response(route, [{**base_local, "activo": state["local"], "estado": "activo" if state["local"] else "apagado", "modelos": [{**model,"disponible":state["local"]}]}], "local")
            page.route("**/api/auth/github/me", lambda r: r.fulfill(status=503, json={"detail":"fixture unavailable"}) if state.get("auth_error") else r.fulfill(json={"autenticado":state["auth"],"configurada":True,"login":"fixture" if state["auth"] else None}))
            def logout(r):
                if state.get("logout_error"):
                    r.fulfill(status=503, json={"detail":"fixture unavailable"})
                else:
                    state["auth"]=False
                    r.fulfill(json={"ok":True})
            page.route("**/api/auth/github/logout", logout)
            def cli_rows():
                if case=="auto-native-cli":
                    return [{**cli,"conectado":state["auto_linked"],"cuenta_compartida":state["auto_linked"]},
                            {**cli,"id":"antigravity","nombre":"Antigravity","conectado":state["auto_linked"],"cuenta_compartida":state["auto_linked"]}]
                return [cli] if case=="cli" else [{**cli,"conectado":state["native_linked"],"cuenta_compartida":state["native_linked"],"sesion_nativa":not state["native_linked"]}] if case=="native-cli" else []
            page.route("**/api/conexiones", lambda r: response(r, cli_rows(), "cli"))
            def auto_native(r):
                assert state["auth"] and r.request.method=="POST"
                if case=="auto-native-cli":
                    state["auto_linked"]=True
                response(r,[{"id":x,"conectado":state["auto_linked"],"estado":"conectado" if state["auto_linked"] else "no_disponible"} for x in ("codex","antigravity")],"auto")
            page.route("**/api/conexiones/reutilizar-locales",auto_native)
            def link_native(r):
                assert r.request.url.endswith("?solo_nativa=true")
                state["native_linked"]=True
                response(r,{"conectado":True},"native-link")
            page.route("**/api/conexiones/codex/iniciar*", link_native)
            page.route("**/api/conexiones/codex/identidad", lambda r:r.fulfill(json={"estado_identidad":"no_expuesta","conectado":True}))
            page.route("**/api/conexiones/api-key", lambda r: response(r, [{**api, "conectado":state["api"], "modelo":"api-fixture" if state["api"] else None, "url_clave":"https://example.invalid"}] if case in ("api","configure-api") else [],"api"))
            page.route("**/api/conexiones/api-key/openai/modelos", lambda r: response(r,{"estado":"listado","actual":None,"fuente":"fixture","modelos":[{"id":"api-fixture","nombre":"API fixture"}]},"api-catalog"))
            def connect_api(r):
                assert r.request.post_data_json["clave"] == "fixture-key-never-real"
                assert r.request.post_data_json["modelo"] == "api-fixture"
                state["api"]=True
                response(r,{"conectado":True,"modelo":"api-fixture"},"api-connect")
            page.route("**/api/conexiones/api-key/openai", connect_api)
            page.route("**/api/conexiones/llm-locales", inventory)
            page.route("**/api/conexiones/codex/modelos*", lambda r: response(r,catalog,"models"))
            page.route("**/api/conexiones/local-lmstudio/modelos*", lambda r: r.fulfill(json={"estado":"listado","actual":None,"fuente":"fixture","modelos":[model]}))
            page.route("**/api/conexiones/versiones-cli*", lambda r:r.fulfill(json=[]))
            page.route("**/api/conexiones/llm-locales/local-lmstudio/activar", lambda r: (state.update(local=True), response(r,{**base_local,"ok":True,"activo":True,"estado":"activo","modelos":[model]},"activate")))
            page.route("**/api/conexiones/*/probar", lambda r: response(r,{"ok":True,"modelo":model["id"],"entrada":1,"salida":1},"inference"))
            page.route("**/api/projects", lambda r:r.fulfill(json=[]))
            page.goto(URL)
            expect(page.get_by_text("Inicia sesión para usar OpenMeld")).to_be_visible()
            assert not calls, calls
            state["auth"] = True
            page.evaluate("window.dispatchEvent(new Event('openmeld:github-auth'))")
            prompt = page.get_by_role("textbox",name="Describe tu idea")
            expect(prompt).to_be_enabled()
            prompt.fill("Quiero crear una página para mi negocio.")
            send = page.get_by_role("button",name="Buscar soluciones")
            if case in ("local","cli","api"):
                expected = {"local":"qwen-fixture","cli":"cli-fixture","api":"api-fixture"}[case]
                expect(page.get_by_role("button",name="Motor de IA:",exact=False)).to_contain_text(expected,timeout=20000)
                expect(send).to_be_enabled()
                assert "inference" not in calls
                if case=="local":
                    page.get_by_role("button",name="Probar conexión",exact=True).click()
                    expect(page.get_by_text("El modelo respondió correctamente.")).to_be_visible()
                    page.get_by_role("button",name="Configurar IA",exact=True).click()
                    d=page.get_by_role("dialog",name="Configurar IA")
                    expect(d.get_by_role("button",name="IA local",exact=True)).to_be_visible()
                    assert d.evaluate("(el) => el.scrollWidth <= el.clientWidth + 1")
                    d.get_by_role("button",name="Listo",exact=True).click()
            elif case=="auto-native-cli":
                expect(page.get_by_role("button",name="Motor de IA:",exact=False)).to_contain_text("cli-fixture",timeout=25000)
                expect(send).to_be_enabled()
                assert calls.count("auto")==1 and "native-link" not in calls and "inference" not in calls
                page.get_by_role("button",name="Configurar IA",exact=True).click()
                d=page.get_by_role("dialog",name="Configurar IA")
                d.get_by_role("button",name="CLI",exact=True).click()
                expect(d.get_by_text("Cuenta del equipo conectada",exact=False)).to_have_count(2)
                expect(d.get_by_role("button",name="Usar cuenta del equipo",exact=True)).to_have_count(0)
                d.get_by_role("button",name="Listo",exact=True).click()
            elif case=="native-cli":
                expect(page.get_by_text("Se encontró una sesión de CLI iniciada.",exact=False)).to_be_visible(timeout=20000)
                assert "native-link" not in calls
                expect(send).to_be_disabled()
                page.get_by_role("button",name="Motor de IA: Configurar IA").click()
                d=page.get_by_role("dialog",name="Configurar IA")
                d.get_by_role("button",name="CLI",exact=True).click()
                expect(d.get_by_text("Sesión de Codex iniciada",exact=False)).to_be_visible()
                d.get_by_role("button",name="Usar cuenta del equipo",exact=True).click()
                motor=page.get_by_role("dialog",name="Motor de IA")
                expect(motor.get_by_text("Cuenta conectada",exact=True)).to_be_visible(timeout=20000)
                motor.get_by_role("button",name="CLI fixture",exact=False).click()
                motor.get_by_role("button",name="Listo",exact=True).click()
                expect(send).to_be_enabled()
                assert calls.count("native-link")==1 and "inference" not in calls
            else:
                expect(page.get_by_text("No se encontró una IA disponible.",exact=False)).to_be_visible(timeout=20000)
                expect(send).to_be_disabled()
                if case=="offline":
                    page.get_by_role("button",name="Motor de IA: Configurar IA").click()
                    d=page.get_by_role("dialog",name="Configurar IA")
                    d.get_by_role("button",name="IA local",exact=True).click()
                    d.get_by_role("button",name="Iniciar servidor",exact=True).click()
                    expect(d.get_by_text("Servidor activo",exact=True)).to_be_visible()
                    d.get_by_role("button",name="Listo",exact=True).click()
                    expect(send).to_be_enabled()
                    assert "activate" in calls
                elif case=="configure-api":
                    page.get_by_role("button",name="Motor de IA: Configurar IA").click()
                    d=page.get_by_role("dialog",name="Configurar IA")
                    d.get_by_role("button",name="API key",exact=True).click()
                    d.get_by_role("textbox",name="Buscar proveedor").fill("OpenAI")
                    d.get_by_role("button",name="Configurar",exact=True).click()
                    d.get_by_label("Clave API").fill("fixture-key-never-real")
                    d.get_by_role("button",name="Buscar modelos",exact=True).click()
                    expect(d.locator("select#ia-modelo")).to_be_visible()
                    d.locator("select#ia-modelo").select_option("api-fixture")
                    d.get_by_role("button",name="Conectar y comprobar",exact=True).click()
                    expect(d.get_by_text("api-fixture · Guardado en este PC",exact=False)).to_be_visible()
                    d.get_by_role("button",name="Listo",exact=True).click()
                    expect(send).to_be_enabled()
                    assert "api-connect" in calls and "api-catalog" in calls
                    assert "fixture-key-never-real" not in page.evaluate("JSON.stringify(localStorage)")
            state["auth"]=False
            page.evaluate("window.dispatchEvent(new Event('openmeld:github-auth'))")
            expect(page.get_by_text("Inicia sesión para usar OpenMeld")).to_be_visible()
            expect(send).to_be_disabled()
            if case=="auto-native-cli":
                state["auth"]=True
                page.evaluate("window.dispatchEvent(new Event('openmeld:github-auth'))")
                expect(page.get_by_role("button",name="Motor de IA:",exact=False)).to_contain_text("cli-fixture",timeout=25000)
                expect(send).to_be_enabled()
                assert calls.count("auto")==2 and "native-link" not in calls and "inference" not in calls
                # A real browser reload with the authenticated fixture restores discovery.
                page.reload()
                expect(prompt).to_be_enabled()
                prompt.fill("Quiero crear una página para mi negocio.")
                expect(page.get_by_role("button",name="Motor de IA:",exact=False)).to_contain_text("cli-fixture",timeout=25000)
                expect(send).to_be_enabled()
                assert calls.count("auto")==3 and "inference" not in calls
                # A failed /me cannot become an explicit logout.
                state["auth_error"]=True
                page.evaluate("window.dispatchEvent(new Event('openmeld:github-auth'))")
                expect(page.get_by_text("No se pudo comprobar la sesión. OpenMeld volverá a intentarlo.")).to_be_visible()
                expect(page.get_by_text("Inicia sesión para usar OpenMeld")).to_have_count(0)
                expect(page.get_by_role("button",name="Cerrar sesión de GitHub")).to_be_visible()
                state["auth_error"]=False
                expect(page.get_by_text("No se pudo comprobar la sesión. OpenMeld volverá a intentarlo.")).to_have_count(0,timeout=10000)
                state["logout_error"]=True
                close=page.get_by_role("button",name="Cerrar sesión de GitHub")
                close.click()
                expect(close).to_have_attribute("title","No se pudo cerrar sesión. Reintenta.")
                expect(prompt).to_be_enabled()
                state["logout_error"]=False
                close.click()
                expect(page.get_by_text("Inicia sesión para usar OpenMeld")).to_be_visible()
                expect(prompt).to_be_disabled()
            assert not errors, errors
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            print(f"{case}/{width}: authentication, catalog, selection, readiness, logout OK")
            page.close()
    browser.close()
