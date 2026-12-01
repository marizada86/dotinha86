"""Percorre os tutoriais do Guia e tira um print por passo (PLAN-DOTA86-010 §3.4, SPEC-DOTA86-011).

Uso (site rodando com `docker compose up -d`, login de desenvolvimento ligado):

    python tools/guide_shots.py --out .atena/generated/guide-r1 --user guia_$RANDOM

Para cada tarefa e cada tamanho de tela (1440 × 900 e 390 × 844): entra com um jogador novo, abre o tutorial,
fotografa cada passo e avança como o jogador faria (Próximo, ou clique no destaque). Falha (código 1) se um
passo não avançar em 10 s ou se o alvo não aparecer. Grava `index.json` com os passos e os erros de console.
Depende do Playwright (só desenvolvimento, aprovado na Q7 do PLAN-DOTA86-008).
"""
import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

VIEWPORTS = {"desktop": {"width": 1440, "height": 900}, "mobile": {"width": 390, "height": 844}}
# tarefa → (página de partida, rótulo do botão que abre o tutorial)
TASKS = {
    "first-deck": ("inicio", "Guia: montar o primeiro time"),
    "demo": ("biblia", "Testar o holofote"),
}
LAYER = "[data-guide-run]"
BALLOON = ".guide-layer .guide-balloon"


def visible_target(page, target):
    """1º elemento visível com a marca (ou o botão do menu, se o item do menu estiver escondido)."""
    for loc in page.locator(f'[data-guide="{target}"]').all():
        if loc.is_visible() and loc.bounding_box() and loc.bounding_box()["x"] + loc.bounding_box()["width"] > 0:
            return loc
    if target.startswith("nav."):
        menu = page.locator('[data-guide="nav.menu"]')
        if menu.is_visible():
            return menu
    return None


def run_task(page, base, task, out, prefix, report):
    start, label = TASKS[task]
    page.goto(f"{base}/#/{start}")
    page.wait_for_load_state("networkidle")
    page.get_by_role("button", name=label).click()
    page.wait_for_selector(LAYER, timeout=5000)
    shots = 0
    for _ in range(30):
        if not page.locator(LAYER).count():
            break
        layer = page.locator(LAYER)
        idx = layer.get_attribute("data-guide-step")
        via = layer.get_attribute("data-guide-via")
        target = layer.get_attribute("data-guide-target")
        page.wait_for_timeout(1000)                     # balão assenta (espera do alvo + animação)
        shots += 1
        name = f"{prefix}-{task}-{shots:02d}-passo{int(idx) + 1}{'-menu' if via else ''}.png"
        page.screenshot(path=out / name)
        balloon = page.locator(BALLOON)
        text = balloon.locator(".guide-text").inner_text() if balloon.count() else ""
        report["steps"].append({"task": task, "viewport": prefix, "step": int(idx) + 1, "target": target,
                                "text": text, "shot": name})
        nxt = balloon.get_by_role("button", name="Próximo")
        done = balloon.get_by_role("button", name="Concluir")
        if done.count():
            done.click()
        elif nxt.count():
            nxt.click()
        else:
            loc = visible_target(page, target)
            if loc is None:
                raise RuntimeError(f"{task} passo {int(idx) + 1}: alvo {target} não apareceu")
            loc.click()
        # espera mudar de passo (ou o menu abrir, no celular) ou o tutorial fechar
        page.wait_for_function(
            "([sel, idx, via]) => { const l = document.querySelector(sel);"
            " return !l || l.dataset.guideStep !== idx || l.dataset.guideVia !== via; }",
            arg=[LAYER, idx, via], timeout=10000)
    if page.locator(LAYER).count():
        raise RuntimeError(f"{task}: o tutorial não terminou")
    page.wait_for_timeout(400)
    page.screenshot(path=out / f"{prefix}-{task}-{shots + 1:02d}-fim.png")
    return shots


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:5173")
    ap.add_argument("--user", required=True, help="prefixo do usuário de desenvolvimento (um novo por tela)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--browser", default="msedge", help="msedge (padrão) ou chromium")
    ap.add_argument("--tasks", default=",".join(TASKS))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    report = {"base": a.base, "steps": [], "console_errors": [], "failures": []}

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=None if a.browser == "chromium" else a.browser)
        for vp_name, vp in VIEWPORTS.items():
            for task in a.tasks.split(","):
                ctx = browser.new_context(viewport=vp, device_scale_factor=1, locale="pt-BR")
                page = ctx.new_page()
                page.on("console", lambda m, v=vp_name: m.type == "error" and report["console_errors"].append(
                    {"viewport": v, "url": page.url, "text": m.text}))
                page.goto(a.base + "/")
                page.wait_for_load_state("networkidle")
                page.get_by_placeholder("usuário").fill(f"{a.user}_{vp_name}_{task}".replace("-", "_"))
                page.get_by_role("button", name="Entrar").click()
                page.wait_for_selector("nav.side", timeout=15000)
                try:
                    n = run_task(page, a.base, task, out, vp_name, report)
                    print(f"{vp_name} {task}: {n} passos")
                except Exception as e:  # noqa: BLE001 — registra e segue para a próxima
                    page.screenshot(path=out / f"{vp_name}-{task}-FALHA.png")
                    report["failures"].append({"viewport": vp_name, "task": task, "error": str(e)})
                    print(f"{vp_name} {task}: FALHA {e}")
                ctx.close()
        browser.close()

    (out / "index.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(report['steps'])} passos · {len(report['failures'])} falhas · {len(report['console_errors'])} erros de console")
    return 1 if report["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
