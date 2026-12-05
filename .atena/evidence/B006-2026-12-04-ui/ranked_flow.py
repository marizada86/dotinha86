"""Fluxo local de Ranked casual para B-006, apenas com conta playtester dedicada."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5173"
USER = "b006integrated_1440"
OUT = Path(__file__).with_name("ranked-flow.json")

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge")
    context = browser.new_context(viewport={"width": 1440, "height": 900}, locale="pt-BR", reduced_motion="reduce")
    page = context.new_page()
    api_responses = []
    def capture(response):
        if "/api/" in response.url:
            row = {"url": response.url, "status": response.status}
            if "/api/pvp/opponents" in response.url:
                try:
                    row["body"] = response.json()
                except Exception:
                    pass
            api_responses.append(row)
    page.on("response", capture)
    page.goto(BASE + "/")
    page.wait_for_load_state("networkidle")
    page.get_by_placeholder("usuário").fill(USER)
    page.get_by_role("button", name="Entrar").click()
    page.wait_for_selector("nav.side", state="attached", timeout=15000)
    page.goto(BASE + "/#/pvp")
    page.wait_for_load_state("networkidle")
    deck_select = page.get_by_label("Deck de ataque")
    deck_select.wait_for(state="visible", timeout=15000)
    page.wait_for_function("() => document.querySelector('select[aria-label=\"Deck de ataque\"]')?.value", timeout=15000)
    selected_deck = deck_select.input_value()
    search = page.get_by_role("button", name="Procurar oponentes")
    if search.count():
        search.click()
    try:
        page.locator(".pvp-opps li").first.wait_for(state="visible", timeout=20000)
    except Exception:
        result = {"user": USER, "stage": "opponents", "selected_deck": selected_deck,
                  "body": page.locator("body").inner_text()[:5000],
                  "api_responses": api_responses}
        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        context.close()
        browser.close()
        raise SystemExit(2)
    opponent_row = page.locator(".pvp-opps li").first
    opponent_before = opponent_row.inner_text()
    opponent_row.get_by_role("button", name="Desafiar").click()
    dialog = page.get_by_role("dialog", name="Preparar desafio")
    dialog.wait_for(state="visible", timeout=15000)
    forecast = dialog.locator(".challenge-build").inner_text()
    with page.expect_response(lambda response: "/api/pvp/battle" in response.url, timeout=30000) as response_info:
        dialog.get_by_role("button", name="Iniciar partida").click()
    response = response_info.value
    payload = response.json()
    log = payload.get("log") or []
    log_rows = log if isinstance(log, list) else str(log).splitlines()
    purchases = [str(row) for row in log_rows if "LOJA" in str(row).upper() or "COMPRA" in str(row).upper()]
    result = {
        "user": USER,
        "viewport": [1440, 900],
        "opponent": opponent_before,
        "selected_deck": selected_deck,
        "preparation_opened": True,
        "forecast": forecast,
        "battle_status": response.status,
        "match_mode": payload.get("mode"),
        "casual": payload.get("casual"),
        "match_id": payload.get("id"),
        "purchase_events": purchases,
        "log_type": type(log).__name__,
        "log_rows": len(log_rows),
        "trace_present": bool(payload.get("trace")),
        "api_responses": api_responses,
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    context.close()
    browser.close()
