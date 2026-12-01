"""Capturas do site local para as evidências de UI (SPEC-DOTA86-009).

Uso (site rodando com `docker compose up -d`, login de desenvolvimento ligado):

    python tools/ui_shots.py --out .atena/generated/ui-r0 --user e2e159567
    python tools/ui_shots.py --out .atena/generated/ui-r0-novo --user ui_novo_$RANDOM

Gera uma imagem por página em computador (1440 × 900) e celular (390 × 844) e um `index.json` com erros de
console. Depende do Playwright (só desenvolvimento, aprovado na Q7 do PLAN-DOTA86-008) e usa o Microsoft Edge
instalado (`--browser chromium` para usar o navegador do Playwright).
"""
import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGES = ["inicio", "colecao", "loja", "combate", "decks", "pve", "partidas", "marizetes"]
VIEWPORTS = {"desktop": {"width": 1440, "height": 900}, "mobile": {"width": 390, "height": 844}}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:5173")
    ap.add_argument("--user", required=True, help="usuário do login de desenvolvimento (cria se não existir)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--browser", default="msedge", help="msedge (padrão) ou chromium")
    ap.add_argument("--pages", default=",".join(PAGES))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    report = {"base": a.base, "user": a.user, "shots": [], "console_errors": []}

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=None if a.browser == "chromium" else a.browser)
        for vp_name, vp in VIEWPORTS.items():
            ctx = browser.new_context(viewport=vp, device_scale_factor=1, locale="pt-BR")
            page = ctx.new_page()
            page.on("console", lambda m, v=vp_name: m.type == "error" and report["console_errors"].append(
                {"viewport": v, "url": page.url, "text": m.text}))
            page.goto(a.base + "/")
            page.wait_for_load_state("networkidle")
            if page.get_by_placeholder("usuário").count():
                page.screenshot(path=out / f"{vp_name}-00-entrada.png", full_page=True)
                page.get_by_placeholder("usuário").fill(a.user)
                page.get_by_role("button", name="Entrar").click()
                page.wait_for_selector("nav.side", timeout=15000)
            for i, pid in enumerate(a.pages.split(","), start=1):
                page.goto(f"{a.base}/#/{pid}")
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(600)          # animações de entrada e pedidos em série
                name = f"{vp_name}-{i:02d}-{pid}.png"
                page.screenshot(path=out / name, full_page=True)
                report["shots"].append(name)
            ctx.close()
        browser.close()

    (out / "index.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(report['shots'])} capturas em {out} · {len(report['console_errors'])} erros de console")
    return 0


if __name__ == "__main__":
    sys.exit(main())
