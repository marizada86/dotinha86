"""Fluxo local de Carreira para B-006, em conta de playtester dedicada."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5173"
USER = "b006integrated_360"
OUT = Path(__file__).with_name("career-flow.json")

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge")
    context = browser.new_context(viewport={"width": 360, "height": 800}, locale="pt-BR", reduced_motion="reduce")
    page = context.new_page()
    page.set_default_timeout(12000)
    api_responses = []

    def capture(response):
        if "/api/" in response.url:
            row = {"url": response.url, "status": response.status}
            if "/api/pve/circuits" in response.url:
                try:
                    row["body"] = response.json()
                except Exception:
                    pass
            api_responses.append(row)

    page.on("response", capture)
    page.goto(BASE + "/", wait_until="domcontentloaded")
    page.get_by_placeholder("usuário").fill(USER)
    page.get_by_role("button", name="Entrar").click()
    page.wait_for_selector("nav.side", state="attached", timeout=15000)
    page.goto(BASE + "/#/pve", wait_until="domcontentloaded")
    page.get_by_role("button", name="Desafiar").first.wait_for(state="visible", timeout=20000)
    page.get_by_role("button", name="Desafiar").first.click()
    dialog = page.get_by_role("dialog", name="Preparar desafio")
    dialog.wait_for(state="visible", timeout=15000)
    forecast = dialog.locator(".challenge-build").inner_text()
    phase_heights = dialog.locator(".challenge-phase").evaluate_all("els => els.map(el => Math.round(el.getBoundingClientRect().height))")
    prepared = {
        "user": USER,
        "viewport": [360, 800],
        "preparation_opened": True,
        "forecast": forecast,
        "phase_heights_before_change": phase_heights,
        "api_responses": api_responses,
    }
    OUT.write_text(json.dumps(prepared, ensure_ascii=False, indent=2), encoding="utf-8")
    with page.expect_response(lambda response: "/api/pve/battle" in response.url, timeout=30000) as response_info:
        dialog.get_by_role("button", name="Iniciar partida").click()
    response = response_info.value
    payload = response.json()
    log = payload.get("log") or []
    log_rows = log if isinstance(log, list) else str(log).splitlines()
    purchases = [str(row) for row in log_rows if "LOJA" in str(row).upper() or "COMPRA" in str(row).upper()]
    result = {
        "user": USER,
        "viewport": [360, 800],
        "preparation_opened": True,
        "forecast": forecast,
        "phase_heights_before_change": phase_heights,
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
    print(json.dumps(result, ensure_ascii=True, indent=2))
    context.close()
    browser.close()
