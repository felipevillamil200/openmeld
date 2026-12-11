"""Smoke test of the landing. Run with Vite active and Python Playwright installed.
API responses are intercepted: this test never creates a real project or spends tokens.
"""
from playwright.sync_api import sync_playwright, expect
import re

LANDING = "http://localhost:5173/"
URL = LANDING + "inicio"

with sync_playwright() as p:
    try:
        browser = p.chromium.launch()
    except Exception:
        browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(LANDING)
    expect(page.get_by_role("heading", level=1)).to_contain_text("El mundo ya escribió el código")
    expect(page.locator("textarea")).to_have_count(0)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(page.get_by_role("link", name="Probar OpenMeld")).to_be_visible()
    page.get_by_role("link", name="Probar OpenMeld").click()
    expect(page).to_have_url(URL)
    print("Landing desktop: marketing only, CTA navigates to /inicio.")
    expect(page.get_by_role("heading", level=1)).to_contain_text("Antes de programar")
    expect(page).to_have_title(re.compile("OpenMeld"))
    submit = page.get_by_role("button", name="Descubrir soluciones")
    expect(submit).to_be_disabled()
    page.get_by_role("button", name="Tienda deportiva").click()
    expect(page.locator("#desc")).to_have_value(re.compile("SportZone"))
    expect(submit).to_be_enabled()
    page.locator("label.om-mode").filter(has_text="Uso personal").click()
    expect(page.get_by_role("radio", name="Uso personal")).to_be_checked()
    alignment = page.locator("label.om-mode").first.evaluate("(el) => getComputedStyle(el).display")
    assert alignment == "flex", alignment
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert submit.bounding_box()["y"] + submit.bounding_box()["height"] <= 900, "CTA below desktop fold"
    print("Desktop: title, examples, mode selector, no horizontal overflow, visible CTA.")

    calls = []
    def fake_api(route):
        calls.append(route.request.post_data_json)
        route.fulfill(status=422, json={"detail": "Error de prueba controlado"})
    page.route("**/api/projects", fake_api)
    submit.click()
    expect(page.get_by_role("alert")).to_contain_text("Error de prueba controlado")
    expect(submit).to_be_enabled()
    assert calls == [{"descripcion": page.locator("#desc").input_value(), "modo": "personal"}], calls
    assert not errors, errors
    print("API contract (intercepted): correct payload, error visible, retry enabled.")

    page.unroute("**/api/projects", fake_api)
    page.route("**/api/projects/landing-test/events", lambda route: route.fulfill(status=200, content_type="text/event-stream", body="event: fin\ndata: {}\n\n"))
    page.route("**/api/projects/landing-test", lambda route: route.fulfill(status=200, json={"id": "landing-test", "descripcion": "Prueba", "modo": "personal", "status": "trabajando", "events": [], "uso": {"entrada": 0, "salida": 0, "llamadas": 0, "tope": 0, "agotado": False}, "entrega": False}))
    page.route("**/api/projects", lambda route: route.fulfill(status=200, json={"id": "landing-test"}))
    submit.click()
    expect(page).to_have_url(re.compile("/proyecto/landing-test$"))
    print("API success (intercepted): navigates to project route.")

    mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    mobile.goto(LANDING)
    expect(mobile.get_by_role("heading", level=1)).to_be_visible()
    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Landing mobile horizontal overflow"
    mobile.get_by_role("link", name="Empezar", exact=True).click()
    expect(mobile).to_have_url(URL)
    print("Landing mobile: no overflow, CTA navigates to /inicio.")
    expect(mobile.get_by_role("heading", level=1)).to_be_visible()
    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Mobile horizontal overflow"
    mobile.get_by_role("button", name="Marca de café").click()
    expect(mobile.locator("#desc")).to_have_value(re.compile("café"))
    mobile.locator("label.om-mode").filter(has_text="Uso personal").click()
    expect(mobile.get_by_role("radio", name="Uso personal")).to_be_checked()
    mobile.get_by_role("button", name="Comenzar a descubrir").click()
    expect(mobile.locator("#desc")).to_be_focused()
    print("Mobile: no horizontal overflow, example, mode selector, final CTA focus.")
    browser.close()
