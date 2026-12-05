"""Confirma leitura do deck salvo no editor e na preparação de Carreira."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5173"
USER = "b006integrated_360"
OUT = Path(__file__).with_name("reopen-check.json")

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge")
    context = browser.new_context(viewport={"width": 1440, "height": 900}, locale="pt-BR", reduced_motion="reduce")
    page = context.new_page()
    page.set_default_timeout(12000)
    page.goto(BASE + "/", wait_until="domcontentloaded")
    page.get_by_placeholder("usuário").fill(USER)
    page.get_by_role("button", name="Entrar").click()
    page.wait_for_selector("nav.side", state="attached", timeout=15000)
    page.goto(BASE + "/#/decks", wait_until="domcontentloaded")
    page.get_by_role("heading", name="Decks").wait_for(state="visible")
    editor = page.locator("section.deck-head")
    editor.wait_for(state="visible")
    editor_name = editor.locator("input").input_value()
    deck_tabs = page.get_by_role("tab").all_text_contents()
    page.goto(BASE + "/#/pve", wait_until="domcontentloaded")
    page.get_by_role("button", name="Desafiar").first.wait_for(state="visible", timeout=20000)
    page.get_by_role("button", name="Desafiar").first.click()
    dialog = page.get_by_role("dialog", name="Preparar desafio")
    dialog.wait_for(state="visible")
    selected_deck = dialog.locator(".challenge-select select").input_value()
    result = {
        "user": USER,
        "editor_opened": True,
        "editor_name": editor_name,
        "editor_tabs": deck_tabs,
        "preparation_reopened": True,
        "selected_deck_id": selected_deck,
        "forecast_visible": bool(dialog.locator(".challenge-build").inner_text()),
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=True, indent=2))
    context.close()
    browser.close()
