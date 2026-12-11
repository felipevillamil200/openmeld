"""Verify the local public site with Vite running; no real API calls."""
from playwright.sync_api import sync_playwright, expect
import re

BASE = "http://localhost:5173"
ROUTES = [
    ("/nosotros", "Crear tecnología"),
    ("/precio", "Invierte en construir"),
    ("/blog", "Construir mejor"),
    ("/blog/antes-de-programar", "Antes de programar"),
    ("/blog/lanzamiento-openmeld", "El futuro no necesita"),
    ("/faq", "Todo empieza"),
]
with sync_playwright() as p:
    try:
        browser = p.chromium.launch()
    except Exception:
        browser = p.chromium.launch(channel="chrome")
    for width, height in [(1440, 900), (390, 844)]:
        page = browser.new_page(viewport={"width": width, "height": height})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(BASE)
        for label, route in [("Nosotros","/nosotros"),("Precios","/precio"),("Blog","/blog")]:
            nav = page.get_by_role("navigation", name="Navegación principal")
            nav.get_by_role("link", name=label, exact=True).click()
            expect(page).to_have_url(BASE+route)
            expect(nav.get_by_role("link", name=label, exact=True)).to_have_attribute("aria-current", "page")
        for route, title in ROUTES:
            page.goto(BASE+route)
            expect(page.get_by_role("heading", level=1)).to_contain_text(title)
            expect(page).to_have_title(re.compile("OpenMeld"))
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, route)
        faq = page.locator("details").first
        faq.locator("summary").click()
        expect(faq).to_have_attribute("open", "")
        page.goto(BASE+"/blog")
        page.get_by_role("link", name="Leer artículo").first.click()
        expect(page).to_have_url(BASE+"/blog/antes-de-programar")
        expect(page.get_by_role("link", name="Leer en la Wiki")).to_have_attribute("href", re.compile("github.com/.*/wiki"))
        page.get_by_role("link", name="Volver al blog").click()
        expect(page).to_have_url(BASE+"/blog")
        page.goto(BASE+"/precio")
        expect(page.get_by_text("Tarifas por definir")).to_be_visible()
        page.get_by_role("link", name="Probar la aplicación").click()
        expect(page).to_have_url(BASE+"/inicio")
        expect(page.locator("#desc")).to_be_visible()
        assert not errors, errors
        print(f"{width}px: all routes, active navigation, article links, FAQ, pricing CTA and no overflow passed.")
        page.close()
    browser.close()
