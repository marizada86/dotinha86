"""Verificação visual do lote B-007 em Carreira e Ranked, sem iniciar partida."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5173"
USER = "b006integrated_360"
OUT = Path(__file__).with_name("b007-visual-check.json")
SCREEN = Path(__file__).with_name("screenshots")
SCREEN.mkdir(exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge")
    context = browser.new_context(viewport={"width": 1440, "height": 900}, locale="pt-BR", reduced_motion="reduce")
    page = context.new_page()
    page.set_default_timeout(15000)
    page.goto(BASE + "/", wait_until="domcontentloaded")
    page.get_by_placeholder("usuário").fill(USER)
    page.get_by_role("button", name="Entrar").click()
    page.wait_for_selector("nav.side", state="attached", timeout=15000)
    results = {"user": USER, "matches_started": False, "modes": {}}

    def inspect_modal(mode):
        dialog = page.get_by_role("dialog", name="Preparar desafio")
        dialog.wait_for(state="visible")
        dialog.locator(".challenge-phase").first.wait_for(state="visible", timeout=20000)
        page.wait_for_function("() => document.querySelectorAll('.challenge-phase').length === 3 && !document.querySelector('[aria-busy=true]')", timeout=20000)
        sample = {"hero_count": dialog.locator(".challenge-opponent-hero").count(),
                  "hero_names": dialog.locator(".challenge-opponent-hero-name b").all_text_contents(),
                  "phase_heights": [], "overflow": {}, "power_colors": {}}
        page.keyboard.press("Tab")
        sample["keyboard_focus_inside_dialog"] = dialog.evaluate("el => el.contains(document.activeElement)")
        for width in (1440, 768, 360):
            page.set_viewport_size({"width": width, "height": 900 if width > 400 else 800})
            sample["phase_heights"].append({"width": width,
                "heights": dialog.locator(".challenge-phase").evaluate_all("els => els.map(el => Math.round(el.getBoundingClientRect().height))"),
                "overflow": dialog.evaluate("el => el.scrollWidth > el.clientWidth || el.scrollHeight > el.clientHeight && el.clientWidth === 0")})
            sample["overflow"][str(width)] = dialog.evaluate("el => el.scrollWidth > el.clientWidth")
            page.screenshot(path=str(SCREEN / f"{mode}-{width}.png"), full_page=False)
        sample["power_colors"] = dialog.locator(".challenge-power").evaluate_all("els => els.map(el => ({className: el.className, color: getComputedStyle(el).color, text: el.innerText}))")
        return sample

    page.goto(BASE + "/#/pve", wait_until="domcontentloaded")
    page.get_by_role("button", name="Desafiar").first.wait_for(state="visible", timeout=20000)
    page.get_by_role("button", name="Desafiar").first.click()
    results["modes"]["career"] = inspect_modal("career")
    page.get_by_role("button", name="Fechar preparação").click()

    page.goto(BASE + "/#/pvp", wait_until="domcontentloaded")
    deck_select = page.get_by_label("Deck de ataque")
    deck_select.wait_for(state="visible", timeout=15000)
    page.wait_for_function("() => document.querySelector('select[aria-label=\"Deck de ataque\"]')?.value", timeout=15000)
    search = page.get_by_role("button", name="Procurar oponentes")
    if search.count():
        search.click()
    row = page.locator(".pvp-opps li").first
    row.wait_for(state="visible", timeout=20000)
    row.get_by_role("button", name="Desafiar").click()
    results["modes"]["ranked"] = inspect_modal("ranked")
    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(results, ensure_ascii=True, indent=2))
    context.close()
    browser.close()
