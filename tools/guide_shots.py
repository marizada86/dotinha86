"""Percorre os tutoriais do Guia e tira um print por passo (PLAN-DOTA86-010 §3.4, SPEC-DOTA86-011).

Uso (site rodando com `docker compose up -d`, login de desenvolvimento ligado):

    python tools/guide_shots.py --out .atena/generated/guide-r2 --user guia_$RANDOM

Para cada tamanho de tela (1440 × 900 e 390 × 844), um jogador novo faz o caminho do guia na ordem
(PLAN-DOTA86-013 r3: caminho do colecionador até o deck completo → Missão 1 até a Arena → rotina). Cada tutorial é aberto pela página #/guia ("Mostrar
como"), como o jogador faria; o script fotografa cada passo e avança como o jogador (Próximo, ou clique no
destaque). Entre as tarefas, faz o que o jogador faria sozinho (ex.: abrir o resto do pacote inicial e seguir
as dicas do colecionador até o deck completo).
Falha (código 1) se um passo não avançar em 10 s ou se o alvo não aparecer. No fim confere o progresso no
servidor (GET /api/guide). Grava `index.json` com os passos, o progresso e os erros de console.
Depende do Playwright (só desenvolvimento, aprovado na Q7 do PLAN-DOTA86-008).
"""
import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

VIEWPORTS = {"desktop": {"width": 1440, "height": 900}, "mobile": {"width": 390, "height": 844}}
# ordem do caminho (ids iguais aos de web/src/guide/tasks.js e api/game/guide.py); "demo" é o guia vivo
JOURNEY = ["open-starter", "know-cards", "draft-deck", "fill-deck", "save-deck", "first-battle", "amateur", "arena",
           "free-chest", "forge", "fuse", "economy", "sets", "repair", "train", "themed", "requests"]

# Segue as dicas do colecionador pela API, como o jogador faria com os botões (PLAN-DOTA86-013 D5).
FOLLOW_TIPS = """async () => {
  const csrf = document.cookie.split('; ').find((c) => c.startsWith('csrftoken='))?.split('=')[1] ?? '';
  const post = (path, body) => fetch('/api/' + path, {method: 'POST', credentials: 'same-origin',
    headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf}, body: JSON.stringify(body)});
  const cat = await (await fetch('/api/catalog')).json();
  const used = [];
  for (let n = 0; n < 12; n++) {
    const g = await (await fetch('/api/guide')).json();
    if (g.deck.complete) break;
    const t = g.deck.tips.find((x) => x.need !== 'rarity');
    if (!t) break;
    used.push(t.tool + (t.pos ? ':' + t.pos : ''));
    const have = (await (await fetch('/api/collection')).json()).filter((c) => c.kind === 'hero').map((c) => c.card_id);
    if (t.tool === 'forge') await post('combat/forge', {item_id: t.card});
    else if (t.tool === 'themed_position') await post('shop/chest', {source: 'themed', theme: 'position', position: t.pos});
    else if (t.tool === 'free_chest') await post('shop/chest', {source: 'free'});
    else if (t.tool === 'single' && t.need === 'pro')
      await post('shop/single', {kind: 'pro', card_id: cat.pros.find((x) => x.position === t.pos).id});
    else if (t.tool === 'single' && t.need === 'hero')
      await post('shop/single', {kind: 'hero', card_id: cat.heroes.find((h) => h.positions.includes(t.pos) && !have.includes(h.id)).id});
    else if (t.tool === 'single')
      await post('shop/single', {kind: 'item', card_id: cat.items.find((i) => i.tier === 'complete' && i.required_rarity === 'common').id});
    else break;
  }
  return used;
}"""
TASKS = JOURNEY + ["demo"]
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


def after_task(page, base, task, report=None):
    """O que o jogador faz sozinho entre os tutoriais."""
    if task == "fill-deck":                         # segue as dicas até o deck completo
        used = page.evaluate(FOLLOW_TIPS)
        if report is not None:
            report.setdefault("tips_followed", []).append(used)
        return
    if task == "open-starter":                      # abre o resto do pacote inicial
        page.goto(f"{base}/#/loja")
        page.wait_for_load_state("networkidle")
        close = page.locator(".opening-ov .opening-x")      # o tutorial termina com a abertura ainda na tela
        if close.count():
            close.click()
        rest = page.get_by_role("button", name="restantes")
        if rest.count():
            rest.first.click()
            page.wait_for_timeout(2500)
            skip = page.get_by_role("button", name="Pular")
            if skip.count():
                skip.first.click()
            if close.count():
                close.click()


def run_task(page, base, task, out, prefix, report):
    if task == "demo":
        page.goto(f"{base}/#/biblia")
        page.wait_for_load_state("networkidle")
        page.get_by_role("button", name="Testar o holofote").click()
    else:
        page.goto(f"{base}/#/guia")
        page.wait_for_load_state("networkidle")
        # a tarefa tem "Mostrar como" e, desde o Manual (PLAN-016 MAN2), "Saiba mais"
        page.locator(f'[data-guide-task="{task}"] button', has_text="Mostrar como").click()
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
        if "não está na tela agora" in (page.locator(BALLOON).inner_text() if page.locator(BALLOON).count() else ""):
            page.wait_for_timeout(1500)                 # página lenta: o alvo pode chegar depois da espera do balão
        shots += 1
        name = f"{prefix}-{task}-{shots:02d}-passo{int(idx) + 1}{'-menu' if via else ''}.png"
        page.screenshot(path=out / name)
        balloon = page.locator(BALLOON)
        text = balloon.locator(".guide-text").inner_text() if balloon.count() else ""
        whole = balloon.inner_text() if balloon.count() else ""
        report["steps"].append({"task": task, "viewport": prefix, "step": int(idx) + 1, "target": target,
                                "text": text, "shot": name,
                                # o alvo não apareceu (ou estava desativado) e o passo caiu no "use Próximo"
                                "alvo_ausente": "não está na tela agora" in whole,
                                "alvo_desativado": "está desativado agora" in whole})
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
        report["progress"] = {}
        for vp_name, vp in VIEWPORTS.items():
            ctx = browser.new_context(viewport=vp, device_scale_factor=1, locale="pt-BR")
            page = ctx.new_page()
            page.on("console", lambda m, v=vp_name: m.type == "error" and report["console_errors"].append(
                {"viewport": v, "url": page.url, "text": m.text}))
            page.goto(a.base + "/")
            page.wait_for_load_state("networkidle")
            page.get_by_placeholder("usuário").fill(f"{a.user}_{vp_name}")
            page.get_by_role("button", name="Entrar").click()
            page.wait_for_selector("nav.side", state="attached", timeout=15000)
            page.wait_for_timeout(800)
            page.screenshot(path=out / f"{vp_name}-00-inicio-convite.png")
            for task in a.tasks.split(","):
                try:
                    n = run_task(page, a.base, task, out, vp_name, report)
                    print(f"{vp_name} {task}: {n} passos")
                except Exception as e:  # noqa: BLE001 — registra e segue para a próxima
                    page.screenshot(path=out / f"{vp_name}-{task}-FALHA.png")
                    report["failures"].append({"viewport": vp_name, "task": task, "error": str(e)})
                    print(f"{vp_name} {task}: FALHA {e}")
                    page.keyboard.press("Escape")
                after_task(page, a.base, task, report)
            report["progress"][vp_name] = page.evaluate("() => fetch('/api/guide').then((r) => r.json())")
            page.goto(f"{a.base}/#/guia")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(600)
            page.screenshot(path=out / f"{vp_name}-99-guia.png", full_page=True)
            ctx.close()
        browser.close()

    (out / "index.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(report['steps'])} passos · {len(report['failures'])} falhas · {len(report['console_errors'])} erros de console")
    missing = [(s["viewport"], s["task"], s["step"], s["target"]) for s in report["steps"]
               if s.get("alvo_ausente") or s.get("alvo_desativado")]
    print("passos sem o alvo na tela (ausente ou desativado):", missing or "nenhum")
    for vp, g in report.get("progress", {}).items():
        print(vp, "progresso no servidor:", g.get("count"), "feitas:", [k for k, v in g.get("done", {}).items() if v])
    return 1 if report["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
