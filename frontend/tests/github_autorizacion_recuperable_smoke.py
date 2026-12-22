"""Browser smoke: authorization interrupted, resumed and confirmed via /me."""
import os
from playwright.sync_api import sync_playwright, expect

URL = os.getenv("OPENMELD_TEST_URL", "http://localhost:5173/inicio")
FLOW = "fixture-opaque-browser-attempt"
SESSION = "fixture-opaque-browser-session"
device = {"estado": "pendiente", "device_code": FLOW, "user_code": "TEST-CODE",
          "verification_uri": "about:blank", "interval": 1, "expires_in": 120}

with sync_playwright() as p:
    try:
        browser = p.chromium.launch()
    except Exception:
        browser = p.chromium.launch(channel="chrome")
    page = browser.new_page()
    state = {"starts": 0, "polls": 0, "pending": 0}
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))

    def headers(r):
        return r.request.all_headers().get("cookie", "")

    def start(r):
        state["starts"] += 1
        r.fulfill(json=device, headers={"Set-Cookie": f"openmeld_github_flow={FLOW}; Path=/; HttpOnly; SameSite=Lax"})

    def pending(r):
        if f"openmeld_github_flow={FLOW}" in headers(r):
            state["pending"] += 1
            r.fulfill(json=device)
        else:
            r.fulfill(json={"estado": "ninguno"})

    def me(r):
        auth = f"openmeld_github_session={SESSION}" in headers(r)
        r.fulfill(json={"autenticado": auth, "configurada": True, "login": "fixture" if auth else None})

    def poll(r):
        assert r.request.post_data_json["device_code"] == FLOW
        assert f"openmeld_github_flow={FLOW}" in headers(r)
        state["polls"] += 1
        i = state["polls"]
        if i == 1:
            r.fulfill(status=503, json={"detail": "fixture outage"})
        elif i == 2:
            # Authorization already received, first delivery misses cookie.
            r.fulfill(json={"autenticado": True, "login": "fixture"})
        else:
            r.fulfill(json={"autenticado": True, "login": "fixture"},
                      headers={"Set-Cookie": f"openmeld_github_session={SESSION}; Path=/; HttpOnly; SameSite=Lax"})

    page.route("**/api/auth/github/me", me)
    page.route("**/api/auth/github/start", start)
    page.route("**/api/auth/github/pending", pending)
    page.route("**/api/auth/github/poll", poll)
    page.route("**/api/conexiones/**", lambda r: r.fulfill(json=[]))
    page.route("**/api/conexiones", lambda r: r.fulfill(json=[]))
    page.route("**/api/projects", lambda r: r.fulfill(json=[]))
    page.goto(URL)
    expect(page.get_by_text("Inicia sesión para usar OpenMeld")).to_be_visible()
    page.get_by_role("button", name="Iniciar sesión con GitHub").click()
    expect(page.get_by_text("TEST-CODE")).to_be_visible()
    expect(page.get_by_text("Intentando recuperar la autorización. No necesitas iniciar sesión de nuevo.")).to_be_visible(timeout=12000)
    page.reload()
    expect(page.get_by_role("textbox", name="Describe tu idea")).to_be_enabled(timeout=20000)
    expect(page.get_by_role("button", name="Cerrar sesión de GitHub")).to_be_visible()
    assert state["starts"] == 1 and state["polls"] >= 3 and state["pending"] >= 1, state
    page.reload()
    expect(page.get_by_role("textbox", name="Describe tu idea")).to_be_enabled(timeout=10000)
    assert state["starts"] == 1 and not errors, errors
    browser.close()
    print("PASS actual Chromium: temporary failure, reload/resume, lost cookie delivery, confirmation and persisted browser cookie")
