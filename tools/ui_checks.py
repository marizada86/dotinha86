"""Verificações automáticas de layout e acessibilidade do site local (SPEC-DOTA86-009, fase 7).

Uso (site rodando com `docker compose up -d`, login de desenvolvimento ligado):

    python tools/ui_checks.py --out .atena/generated/ui-r7 --user e2e159567
    python tools/ui_checks.py --out .atena/generated/ui-r7 --user e2e159567 --checks overflow,contrast --widths 360

Só lê: não compra, não salva nem desmonta (pode usar a conta de teste). Para cada página e largura mede:

- overflow  transbordo horizontal (página mais larga que a janela) e os elementos que passam da borda;
- targets   alvos de toque menores que 40 × 40 px (só nas larguras < 768, bíblia §10);
- contrast  contraste WCAG pelas cores que o navegador aplica (color-mix, opacidade dos ancestrais e fundo herdado;
            gradiente conta pela pior parada). Texto ≥ 4,5:1, texto grande e ícones ≥ 3:1 (U3);
- focus     varredura por Tab: ordem, contorno visível, elementos clicáveis sem papel acessível e o que não se
            alcança pelo teclado (U1);
- dialogs   foco preso e devolvido nas gavetas, no menu do celular e no modal (cenários fixos, todos só leitura);
- motion    com prefers-reduced-motion: animações que continuam rodando (U7).

Com `--actions NOVO` roda também os fluxos que gastam ou criam algo (baú grátis, salvar deck, replay da 1ª etapa,
modo desmontar, holofote do guia) com contas de dev novas `NOVO_<largura>`. Nunca use a conta de teste ali.

Com `--playtest NOVO` cria contas de dev novas `NOVO_<largura>` já marcadas como playtester
(`manage.py dev_playtester`, pelo `docker compose` do projeto; só com DEBUG) e mede, depois de usar, as telas do modo
playtester: Sandbox com um deck salvo, a partida de teste com o console aberto, o resultado de um lote de 50, as
ferramentas da conta, Partidas com o filtro Teste e uma partida de teste aberta em Partidas (SPEC-DOTA86-012 PT3c e PT4).

Gera `checks.json` (tudo) e `checks.md` (resumo) em --out. Depende só do Playwright (aprovado na Q7 do
PLAN-DOTA86-008) e usa o Microsoft Edge instalado (`--browser chromium` para o navegador do Playwright).
"""
import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGES = ["inicio", "colecao", "loja", "combate", "decks", "pve", "pvp", "partidas", "guia", "marizetes", "biblia", "playtest"]
HEIGHTS = {360: 740, 768: 1024, 1440: 900}
CHECKS = ["overflow", "targets", "contrast", "focus", "dialogs", "motion"]

# ------------------------------------------------------------------ JS executado na página
JS_COMMON = r"""
window.__ui = (() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 1;
  const cx = cv.getContext('2d', { willReadFrequently: true });
  // Converte qualquer cor CSS (rgb, color(srgb ...), oklab, color-mix já resolvido) em [r,g,b,a 0..1].
  const parse = (s) => {
    if (!s || s === 'transparent' || s === 'none') return [0, 0, 0, 0];
    cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = s; cx.fillRect(0, 0, 1, 1);
    const d = cx.getImageData(0, 0, 1, 1).data;
    return [d[0], d[1], d[2], d[3] / 255];
  };
  const over = (top, bot) => { const a = top[3]; return [0, 1, 2].map((i) => top[i] * a + bot[i] * (1 - a)).concat(1); };
  const mix = (a, b, o) => [0, 1, 2].map((i) => a[i] * o + b[i] * (1 - o)).concat(1);
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const hex = (c) => '#' + c.slice(0, 3).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
  const stops = (img) => (img && img !== 'none') ? (img.match(/(rgba?|color|oklab|oklch|hsla?)\([^()]*(\([^()]*\)[^()]*)*\)/g) || []) : [];
  // Cadeia do elemento até a raiz: para cada nível, fundos possíveis (cor + paradas de gradiente) e opacidade.
  const chain = (el) => { const l = []; for (let n = el; n && n.nodeType === 1; n = n.parentElement) l.push(n); return l.reverse(); };
  // Devolve as combinações possíveis [texto, fundo] já compostas, para o pior caso.
  const pairs = (el, fgColor) => {
    const nodes = chain(el);
    let variants = [{ bg: [255, 255, 255, 1], behind: [] }];   // canvas padrão; o body pinta por cima
    let gradient = false;
    for (const n of nodes) {
      const cs = getComputedStyle(n);
      const base = parse(cs.backgroundColor);
      const imgs = stops(cs.backgroundImage).map(parse);
      if (imgs.length) gradient = true;
      const op = parseFloat(cs.opacity);
      const next = [];
      for (const v of variants) {
        const behind = v.bg;
        let layers = [over(base, behind)];
        if (imgs.length) layers = imgs.map((s) => over(s, layers[0]));
        for (const bg of layers) next.push({ bg, behind: op < 1 ? v.behind.concat([[op, behind]]) : v.behind });
      }
      // mantém no máximo 8 variantes (as mais diferentes entre si já bastam para o pior caso)
      variants = next.slice(0, 8);
    }
    const fg = parse(fgColor);
    return { gradient, list: variants.map((v) => {
      let t = over(fg, v.bg), b = v.bg;
      for (let i = v.behind.length - 1; i >= 0; i--) { const [o, beh] = v.behind[i]; t = mix(t, beh, o); b = mix(b, beh, o); }
      return [t, b];
    }) };
  };
  const vis = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) return false;
    const cs = getComputedStyle(el);
    return cs.visibility !== 'hidden' && cs.display !== 'none' && !el.closest('[aria-hidden="true"]:not(svg *)') || false;
  };
  const sel = (el) => {
    if (!el || el.nodeType !== 1) return String(el);
    const parts = [];
    for (let n = el; n && n.nodeType === 1 && parts.length < 4; n = n.parentElement) {
      let s = n.tagName.toLowerCase();
      if (n.id) { s += '#' + n.id; parts.unshift(s); break; }
      const c = [...n.classList].filter((x) => !/^(on|grid|row)$/.test(x)).slice(0, 2);
      if (c.length) s += '.' + c.join('.');
      const g = n.getAttribute('data-guide'); if (g) s += `[data-guide=${g}]`;
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  const name = (el) => (el.getAttribute('aria-label') || el.getAttribute('title') || el.innerText || el.value || '')
    .trim().replace(/\s+/g, ' ').slice(0, 50);
  const INTERACTIVE = 'a[href],button,input,select,textarea,summary,[role=button],[role=tab],[role=link],[role=checkbox],[tabindex]:not([tabindex="-1"])';
  return { parse, ratio, hex, pairs, vis, sel, name, INTERACTIVE };
})();
"""

JS_OVERFLOW = r"""
() => {
  const W = document.documentElement.clientWidth;
  const sw = document.documentElement.scrollWidth;
  const out = [];
  // Ignora o que está dentro de um rolador horizontal próprio (é intencional) e o que está recortado.
  // .main rola a página inteira (overflow: auto): não conta como rolador próprio; medimos ele à parte.
  const main = document.querySelector('main.main');
  const clipped = (el) => { for (let n = el.parentElement; n && n !== document.body && n !== main; n = n.parentElement) {
    const o = getComputedStyle(n).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden' || o === 'clip') return true; } return false; };
  for (const el of document.body.querySelectorAll('*')) {
    if (!__ui.vis(el)) continue;
    const r = el.getBoundingClientRect();
    const lim = main && main.contains(el) ? main.getBoundingClientRect() : { left: 0, right: W };
    if (r.right > lim.right + 1 || r.left < lim.left - 1) {
      if (clipped(el)) continue;
      if (r.right <= 0 || r.left >= W) continue;   // gaveta ou menu inteiro fora da tela (o foco é medido à parte)
      out.push({ sel: __ui.sel(el), left: Math.round(r.left), right: Math.round(r.right), w: Math.round(r.width) });
    }
  }
  // só os mais externos (filhos de quem já transborda repetem o mesmo problema)
  const mainOver = main ? main.scrollWidth - main.clientWidth : 0;
  return { W, sw, mainOver, overflow: sw > W + 1 || mainOver > 1, items: out.slice(0, 25) };
}
"""

JS_TARGETS = r"""
() => {
  const out = [];
  for (const el of document.querySelectorAll(__ui.INTERACTIVE)) {
    if (!__ui.vis(el) || el.disabled) continue;
    if (el.closest('dialog:not([open])')) continue;
    const r = el.getBoundingClientRect();
    if (r.width >= 40 && r.height >= 40) continue;
    // link dentro de texto corrido é exceção do WCAG 2.5.8
    const inline = el.tagName === 'A' && getComputedStyle(el).display === 'inline' && el.parentElement && /^(P|LI|SPAN)$/.test(el.parentElement.tagName);
    out.push({ sel: __ui.sel(el), name: __ui.name(el), w: Math.round(r.width), h: Math.round(r.height), inline });
  }
  return out;
}
"""

JS_CONTRAST = r"""
() => {
  const res = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  for (let t = walker.nextNode(); t; t = walker.nextNode()) {
    if (!t.textContent.trim()) continue;
    const el = t.parentElement;
    if (!el || seen.has(el) || !__ui.vis(el)) continue;
    if (el.closest('dialog:not([open]), script, style, noscript, .sk')) continue;
    seen.add(el);
    const cs = getComputedStyle(el);
    const size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight) >= 700;
    const large = size >= 24 || (bold && size >= 18.66);
    const { gradient, list } = __ui.pairs(el, cs.color);
    let worst = null;
    for (const [f, b] of list) { const r = __ui.ratio(f, b); if (!worst || r < worst.r) worst = { r, f, b }; }
    const disabled = !!el.closest('button:disabled, input:disabled, select:disabled, [aria-disabled="true"]');
    res.push({ kind: 'texto', sel: __ui.sel(el), text: t.textContent.trim().slice(0, 40), size, bold, large,
      need: large ? 3 : 4.5, ratio: +worst.r.toFixed(2), fg: __ui.hex(worst.f), bg: __ui.hex(worst.b), gradient, disabled });
  }
  // ícones (SVG): traço ou preenchimento contra o fundo, meta 3:1
  for (const svg of document.querySelectorAll('svg.ico, svg[role=img]')) {
    if (!__ui.vis(svg) || svg.closest('dialog:not([open])')) continue;
    const cs = getComputedStyle(svg);
    const c = cs.color;   // o sprite desenha com currentColor (icons.svg)
    const host = svg.parentElement;
    const { gradient, list } = __ui.pairs(host, c);
    let worst = null;
    for (const [f, b] of list) { const r = __ui.ratio(f, b); if (!worst || r < worst.r) worst = { r, f, b }; }
    const disabled = !!svg.closest('button:disabled, [aria-disabled="true"]');
    res.push({ kind: 'ícone', sel: __ui.sel(svg), text: svg.getAttribute('aria-label') || '', need: 3,
      ratio: +worst.r.toFixed(2), fg: __ui.hex(worst.f), bg: __ui.hex(worst.b), gradient, disabled });
  }
  return res;
}
"""

JS_FOCUS_INFO = r"""
() => {
  const el = document.activeElement;
  if (!el || el === document.body) return null;
  const cs = getComputedStyle(el);
  const outline = cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2;
  const ring = cs.boxShadow && cs.boxShadow !== 'none';
  const r = el.getBoundingClientRect();
  const role = el.getAttribute('role') || el.tagName.toLowerCase();
  return { sel: __ui.sel(el), name: __ui.name(el), role, outline, ring, outlineColor: __ui.hex(__ui.parse(cs.outlineColor)),
    inView: r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth, inDialog: !!el.closest('dialog[open]'),
    key: el.__uiKey || (el.__uiKey = Math.random().toString(36).slice(2)) };
}
"""

# Elementos com clique do React (ou cursor de mão) sem papel acessível nem foco, e interativos fora do Tab.
JS_CLICKABLES = r"""
() => {
  const NATIVE = /^(A|BUTTON|INPUT|SELECT|TEXTAREA|SUMMARY|LABEL|OPTION|DIALOG)$/;
  const noRole = [], all = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (!__ui.vis(el) || el.closest('dialog:not([open])')) continue;
    const pk = Object.keys(el).find((k) => k.startsWith('__reactProps'));
    const p = pk ? el[pk] : null;
    const click = p && (p.onClick || p.onMouseDown || p.onPointerDown);
    const hand = getComputedStyle(el).cursor === 'pointer' && !(el.parentElement && getComputedStyle(el.parentElement).cursor === 'pointer');
    if ((click || hand) && !NATIVE.test(el.tagName) && !el.closest('button, a[href]') && !el.getAttribute('role') && !el.hasAttribute('tabindex'))
      noRole.push({ sel: __ui.sel(el), name: __ui.name(el), react: !!click, pointer: hand });
    if (el.matches(__ui.INTERACTIVE) && !el.disabled) {
      el.__uiKey = el.__uiKey || Math.random().toString(36).slice(2);
      all.push({ key: el.__uiKey, sel: __ui.sel(el), name: __ui.name(el), tabindex: el.tabIndex });
    }
  }
  return { noRole: noRole.slice(0, 40), all };
}
"""

JS_MOTION = r"""
() => document.getAnimations().filter((a) => a.playState === 'running').map((a) => {
  const t = a.effect?.getComputedTiming?.() || {};
  const target = a.effect?.target;
  return { name: a.animationName || a.transitionProperty || a.constructor.name, sel: target ? __ui.sel(target) : '',
    duration: t.duration, iterations: t.iterations };
}).filter((a) => a.duration > 0)
"""


# ------------------------------------------------------------------ utilidades Python
def login(page, base, user):
    page.goto(base + "/")
    page.wait_for_load_state("networkidle")
    if page.get_by_placeholder("usuário").count():
        page.get_by_placeholder("usuário").fill(user)
        page.get_by_role("button", name="Entrar").click()
        page.wait_for_selector("nav.side", state="attached", timeout=15000)  # no celular a gaveta fechada fica oculta (F1)


def _track_api(page):
    """Conta as chamadas /api/ em andamento na página (a troca de tela é por hash: `networkidle` não espera por elas)."""
    if getattr(page, "_api_pending", None) is not None:
        return
    page._api_pending = set()
    is_api = lambda r: "/api/" in r.url
    page.on("request", lambda r: is_api(r) and page._api_pending.add(r))
    page.on("requestfinished", lambda r: page._api_pending.discard(r))
    page.on("requestfailed", lambda r: page._api_pending.discard(r))


def wait_ready(page, timeout_ms=10000, step_ms=250):
    """Espera a tela terminar de montar: nenhuma chamada /api/ pendente, nenhum esqueleto (.sk, .skel, aria-busy) no
    main e o texto do main estável por 2 leituras. Só `networkidle` + pausa fixa não bastava: medimos telas ainda em
    "Carregando" a 360 px e a lista da Oficina antes de chegar (TELAS-r1)."""
    _track_api(page)
    last, stable = -1, 0
    for _ in range(timeout_ms // step_ms):
        n = page.evaluate("() => { const m = document.querySelector('main');"
                          " return m && !m.querySelector('.sk, .skel, [aria-busy=\"true\"]') ? m.innerText.length : -1; }")
        if page._api_pending:
            n = -1
        stable = stable + 1 if (n > 40 and n == last) else 0
        if stable >= 2:
            return True
        last = n
        page.wait_for_timeout(step_ms)
    return False


def goto(page, base, pid):
    _track_api(page)            # antes de navegar, para contar as chamadas que a tela nova dispara
    page.goto(f"{base}/#/{pid}")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(300)
    wait_ready(page)
    page.evaluate(JS_COMMON)


def focus_walk(page, limit=250):
    """Tab desde o topo até voltar ao início (ou `limit`). Devolve a sequência de focos."""
    page.evaluate("() => { document.activeElement?.blur(); window.scrollTo(0, 0); }")
    seq, first = [], None
    for _ in range(limit):
        page.keyboard.press("Tab")
        info = page.evaluate(JS_FOCUS_INFO)
        if info is None:
            continue
        if first is None:
            first = info["key"]
        elif info["key"] == first:
            break
        seq.append(info)
    return seq


def dialog_trap(page, trigger_js, label, tabs=30):
    """Foca o gatilho, abre com Enter, roda Tab e Shift+Tab, fecha com Esc e confere foco devolvido."""
    r = {"cenario": label}
    ok = page.evaluate(f"() => {{ const el = ({trigger_js})(); if (!el) return false; el.focus(); "
                       "el.__uiTrigger = true; return true; }")
    if not ok:
        r["erro"] = "gatilho não encontrado"
        return r
    page.keyboard.press("Enter")
    page.wait_for_timeout(400)
    page.evaluate(JS_COMMON)
    opened = page.evaluate("() => { const d = document.querySelector('dialog[open]'); "
                           "return d ? __ui.sel(d) : (document.querySelector('.shell.nav-open') ? 'nav' : null); }")
    r["abriu"] = opened
    first = page.evaluate(JS_FOCUS_INFO)
    r["foco_inicial"] = first and first["name"] or first and first["sel"]
    escaped = []
    for key in ["Tab"] * tabs + ["Shift+Tab"] * tabs:
        page.keyboard.press(key)
        info = page.evaluate(JS_FOCUS_INFO)
        # None = foco saiu para a barra do navegador: ciclo normal do <dialog> modal, não é fuga
        if opened != "nav" and info is not None and not info["inDialog"]:
            escaped.append(info and info["sel"])
        if opened == "nav" and info and not page.evaluate("() => !!document.activeElement.closest('nav.side, .menu-btn')"):
            escaped.append(info["sel"])
    r["foco_escapou"] = sorted(set(map(str, escaped)))[:5]
    page.keyboard.press("Escape")
    page.wait_for_timeout(400)
    r["fechou_com_esc"] = page.evaluate("() => !document.querySelector('dialog[open]')"
                                        " && !document.querySelector('body.nav-open, .shell.nav-open')")
    r["foco_devolvido"] = page.evaluate("() => !!document.activeElement?.__uiTrigger")
    r["foco_depois"] = page.evaluate("() => __ui.sel(document.activeElement)")
    page.evaluate("() => document.querySelectorAll('*').forEach((e) => { delete e.__uiTrigger; })")
    return r


DIALOGS = {
    # página: [(rótulo, função JS que devolve o gatilho)]
    "colecao": [("detalhe da carta", "() => document.querySelector('.album .card[role=button], .card[role=button]')")],
    "decks": [("seletor de carta", "() => document.querySelector('.deck-position-card')")],
    "biblia": [
        ("modal de confirmação", "() => [...document.querySelectorAll('button')].find((b) => /Abrir modal/.test(b.innerText))"),
        ("seletor (exemplo)", "() => [...document.querySelectorAll('button')].find((b) => /Abrir seletor/.test(b.innerText))"),
    ],
}
MENU = ("menu do celular", "() => document.querySelector('.menu-btn')")


def summarize(rep):
    L = [f"# ui_checks · {rep['user']} · larguras {rep['widths']}", ""]
    for key, rows in rep["pages"].items():
        L.append(f"## {key}")
        ov = rows.get("overflow")
        if ov:
            L.append(f"- transbordo: {'SIM' if ov['overflow'] else 'não'} (página {ov['sw']}/{ov['W']}, main +{ov.get('mainOver', 0)})"
                     + "".join(f"\n  - `{i['sel']}` {i['left']}→{i['right']}" for i in ov["items"][:6]))
        tg = rows.get("targets")
        if tg is not None:
            small = [t for t in tg if not t["inline"]]
            L.append(f"- alvos < 40 px: {len(small)}" + "".join(
                f"\n  - {t['w']}×{t['h']} `{t['sel']}` {t['name']!r}" for t in small[:12]))
        ct = rows.get("contrast")
        if ct is not None:
            fails = [c for c in ct if c["ratio"] < c["need"] and not c["disabled"]]
            groups = Counter((c["kind"], c["fg"], c["bg"], c["need"], c["ratio"]) for c in fails)
            L.append(f"- contraste: {len(ct)} medidos, {len(fails)} abaixo da meta" + "".join(
                f"\n  - {k[0]} {k[1]} sobre {k[2]}: {k[4]} (meta {k[3]}) ×{n} ex. `{next(c['sel'] for c in fails if (c['kind'], c['fg'], c['bg'], c['need'], c['ratio']) == k)}`"
                for k, n in groups.most_common(15)))
        fc = rows.get("focus")
        if fc:
            nov = [f for f in fc["seq"] if not (f["outline"] or f["ring"])]
            offv = [f for f in fc["seq"] if not f["inView"]]
            L.append(f"- foco: {len(fc['seq'])} paradas; sem contorno: {len(nov)}; fora da tela: {len(offv)}; clicáveis sem papel: {len(fc['noRole'])};"
                     f" fora do Tab: {len(fc['unreached'])}"
                     + "".join(f"\n  - sem contorno `{f['sel']}` {f['name']!r}" for f in nov[:6])
                     + "".join(f"\n  - fora da tela `{f['sel']}` {f['name']!r}" for f in offv[:3])
                     + "".join(f"\n  - sem papel `{c['sel']}` {c['name']!r}" for c in fc["noRole"][:8])
                     + "".join(f"\n  - fora do Tab `{c['sel']}` {c['name']!r}" for c in fc["unreached"][:8]))
        for d in rows.get("dialogs", []):
            L.append(f"- gaveta/modal {d}")
        mo = rows.get("motion")
        if mo is not None:
            L.append(f"- movimento reduzido: {len(mo)} animações rodando" + "".join(
                f"\n  - {m['name']} {m['duration']} ms ×{m['iterations']} `{m['sel']}`" for m in mo[:6]))
        L.append("")
    for key, r in rep.get("actions", {}).items():
        L += [f"## {key}", "```", json.dumps(r, ensure_ascii=False, indent=1)[:3000], "```", ""]
    return "\n".join(L)


def sample_motion(page, ms=1800, step=150):
    """Junta as animações que rodam durante `ms` (para fluxos com ação: baú, replay, guia)."""
    seen = {}
    for _ in range(ms // step):
        for m in page.evaluate(JS_MOTION):
            seen.setdefault((m["name"], m["sel"]), m)
        page.wait_for_timeout(step)
    return list(seen.values())


def click_guide(page, gid, timeout=8000):
    page.locator(f'[data-guide="{gid}"]').first.click(timeout=timeout)


def run_actions(browser, base, user, width, rep):
    """Fluxos que gastam ou criam algo: SÓ com conta de dev nova (nunca a e2e159567).

    Movimento reduzido ligado: baú grátis, Preencher + Salvar deck, Desafiar a 1ª etapa (replay), modo desmontar
    (contraste das cartas bloqueadas a 45%) e o holofote do guia (#/biblia, demonstração)."""
    ctx = browser.new_context(viewport={"width": width, "height": HEIGHTS.get(width, 900)}, device_scale_factor=1,
                              locale="pt-BR", reduced_motion="reduce")
    page = ctx.new_page()
    page.on("console", lambda m: m.type == "error" and rep["console_errors"].append(
        {"w": width, "url": page.url, "text": m.text}))
    login(page, base, user)
    acts = rep.setdefault("actions", {})
    tag = f"@{width} (movimento reduzido)"

    def step(name, fn):
        try:
            acts[f"{name} {tag}"] = fn()
        except Exception as e:      # registra e segue: um fluxo quebrado não esconde os outros
            acts[f"{name} {tag}"] = {"erro": str(e).splitlines()[0]}

    def starter():
        # PLAN-DOTA86-012: a conta nasce sem cartas; abre o pacote inicial pelo botão, um baú por vez
        goto(page, base, "loja")
        page.evaluate(JS_COMMON)
        contrast = [c for c in page.evaluate(JS_CONTRAST) if c["ratio"] < c["need"] and not c["disabled"]]
        opened = 0
        for _ in range(10):
            if not page.query_selector('[data-guide="loja.starter-open"]'):
                break
            click_guide(page, "loja.starter-open")
            # a abertura é uma sobreposição (PLAN-DOTA86-022 U2): com movimento reduzido já nasce pronta; fecha em "Continuar"
            page.locator('[data-guide="loja.opening-close"]').first.click(timeout=8000)
            page.wait_for_timeout(400)
            # o botão fica travado enquanto a Loja se atualiza; depois do último baú o painel some
            page.wait_for_function("() => !document.querySelector('[data-guide=\\\"loja.starter-open\\\"]:disabled')", timeout=15000)
            opened += 1
        return {"abertos": opened, "painel_sumiu": not page.query_selector('[data-guide="loja.starter"]'),
                "contraste": contrast}
    step("pacote inicial", starter)

    def chest():
        goto(page, base, "loja")
        click_guide(page, "loja.free-chest")
        mo = sample_motion(page)
        page.evaluate(JS_COMMON)
        done = page.evaluate("() => /você recebeu|baú [0-9]+ de [0-9]+/i.test(document.querySelector('.opening')?.innerText || '')")
        return {"motion": mo, "aparece_pronto": done, "contraste": [c for c in page.evaluate(JS_CONTRAST)
                                                                     if c["ratio"] < c["need"] and not c["disabled"]]}
    step("abertura de baú", chest)

    def deck():
        goto(page, base, "decks")
        click_guide(page, "decks.autofill")
        page.wait_for_timeout(1500)
        click_guide(page, "decks.save")
        page.wait_for_timeout(1500)
        toast = page.evaluate("() => document.querySelector('.toast-zone')?.innerText || ''")
        return {"toast": toast, "toast_aria_live": page.evaluate(
            "() => document.querySelector('.toast-zone')?.getAttribute('aria-live')")}
    step("salvar deck", deck)

    def replay():
        goto(page, base, "pve")
        click_guide(page, "pve.challenge")
        preparation = page.get_by_role("dialog", name="Preparar desafio")
        preparation.locator(".challenge-positions .challenge-art").first.wait_for(state="visible")
        assert preparation.evaluate("(modal) => modal.scrollWidth <= modal.clientWidth")
        page.keyboard.press("Escape")
        preparation.wait_for(state="hidden")
        assert page.locator('[data-guide="pve.challenge"]').evaluate("(button) => document.activeElement === button")
        click_guide(page, "pve.challenge")
        preparation.get_by_role("button", name="+ Item de mid game", exact=True).click()
        mid_picker = page.get_by_role("dialog", name="Item de mid game")
        mid_picker.wait_for(state="visible")
        page.keyboard.press("Escape")
        mid_picker.wait_for(state="hidden")
        assert preparation.is_visible()
        click_guide(page, "pve.start")
        page.wait_for_timeout(600)
        page.evaluate(JS_COMMON)
        mo = sample_motion(page, 2400)
        live = page.evaluate("() => [...document.querySelectorAll('[aria-live]')].map((e) => __ui.sel(e) + ' = ' + "
                             "e.getAttribute('aria-live') + ': ' + e.innerText.trim().slice(0, 60))")
        skip = page.locator('[data-guide="replay.skip"]').count()
        return {"motion": mo, "aria_live": live, "pular": bool(skip), "contraste": [
            c for c in page.evaluate(JS_CONTRAST) if c["ratio"] < c["need"] and not c["disabled"]]}
    step("replay da 1ª etapa", replay)

    def dismantle():
        goto(page, base, "colecao")
        page.get_by_role("button", name="Selecionar cartas").click()
        page.wait_for_timeout(500)
        page.evaluate(JS_COMMON)
        allc = page.evaluate(JS_CONTRAST)
        blocked = [c for c in allc if ".blocked" in c["sel"] or "blocked" in c["sel"]]
        res = {"bloqueadas_medidas": len(blocked), "abaixo": [c for c in allc if c["ratio"] < c["need"] and not c["disabled"]][:30],
               "dica": page.evaluate("() => [...document.querySelectorAll('.card.blocked')].slice(0, 3).map((e) => "
                                     "e.getAttribute('title') || e.getAttribute('aria-label') || e.getAttribute('aria-disabled'))")}
        page.get_by_role("button", name="Sair da seleção").click()
        return res
    step("modo desmontar", dismantle)

    def guide():
        goto(page, base, "biblia")
        page.get_by_role("button", name="Testar o holofote").click()
        page.wait_for_timeout(500)
        page.evaluate(JS_COMMON)
        mo = sample_motion(page, 1200)
        info = page.evaluate(JS_FOCUS_INFO)
        stops = []
        for _ in range(12):
            page.keyboard.press("Tab")
            f = page.evaluate(JS_FOCUS_INFO)
            stops.append(f and f["sel"])
        role = page.evaluate("() => { const b = document.querySelector('.guide-balloon:not(.static)'); "
                             "return b ? { role: b.getAttribute('role'), label: b.getAttribute('aria-label') || b.getAttribute('aria-labelledby'),"
                             " live: b.getAttribute('aria-live'), modal: b.getAttribute('aria-modal') } : null; }")
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)
        closed = page.evaluate("() => !document.querySelector('.guide-balloon:not(.static)')")
        return {"motion": mo, "foco_ao_abrir": info and info["sel"], "tabs": stops, "balão": role, "fechou_com_esc": closed,
                "contraste": [c for c in page.evaluate(JS_CONTRAST) if c["ratio"] < c["need"] and not c["disabled"]]}
    step("holofote do guia", guide)
    ctx.close()


def measure(page, width, checks):
    """As medidas de página do laço principal (transbordo, alvos, contraste, foco) sobre a tela como está agora."""
    page.evaluate(JS_COMMON)
    rows = {}
    if "overflow" in checks:
        rows["overflow"] = page.evaluate(JS_OVERFLOW)
    if "targets" in checks and width < 768:
        rows["targets"] = page.evaluate(JS_TARGETS)
    if "contrast" in checks:
        rows["contrast"] = page.evaluate(JS_CONTRAST)
    if "focus" in checks:
        cl = page.evaluate(JS_CLICKABLES)
        seq = focus_walk(page, limit=400)
        reached = {f["key"] for f in seq}
        rows["focus"] = {"seq": seq, "noRole": cl["noRole"],
                         "unreached": [c for c in cl["all"] if c["key"] not in reached and c["tabindex"] >= 0]}
    return rows


def run_playtest(browser, base, user, width, rep, checks):
    """Modo playtester depois de usar (SPEC-DOTA86-012 PT3c). Cria a conta `user` (nova) como playtester."""
    subprocess.run(["docker", "compose", "exec", "-T", "api", "python", "manage.py", "dev_playtester", user],
                   cwd=Path(__file__).resolve().parents[1], check=True, capture_output=True)
    ctx = browser.new_context(viewport={"width": width, "height": HEIGHTS.get(width, 900)}, device_scale_factor=1,
                              locale="pt-BR")
    page = ctx.new_page()
    page.on("console", lambda m: m.type == "error" and rep["console_errors"].append(
        {"w": width, "url": page.url, "text": m.text}))
    login(page, base, user)
    pages = rep["pages"]

    def take(name, fn):
        key = f"playtest: {name} @{width}"
        try:
            fn()
            pages[key] = measure(page, width, checks)
        except Exception as e:      # registra e segue
            pages[key] = {"erro": str(e).splitlines()[0]}
            rep.setdefault("actions", {})[key] = {"erro": str(e).splitlines()[0]}

    def sandbox():
        goto(page, base, "playtest")
        page.get_by_role("button", name="Preencher pelo motor").click()
        page.wait_for_selector(".deck-formation-portrait .challenge-art")
        page.get_by_role("button", name="Salvar").click()
        page.wait_for_timeout(1500)
    take("sandbox com deck salvo", sandbox)

    def match():
        page.get_by_role("tab", name="Partida de teste").click()
        page.get_by_role("button", name="Jogar partida de teste").click()
        page.wait_for_selector(".console-ev", timeout=20000)
        page.locator('[data-guide="replay.skip"]').click()
        page.locator(".console-ev.t-duelo").first.click()
        page.wait_for_timeout(400)
    take("partida de teste com o console", match)

    def batch():      # PT4: lote de 50 com o resultado e a lista de seeds
        page.locator(".pt-batch .chip", has_text="50").first.click()
        page.get_by_role("button", name="Simular 50 partidas").click()
        page.wait_for_selector(".pt-batch-table tbody tr", timeout=20000)
        page.locator(".pt-batch-result").scroll_into_view_if_needed()
    take("lote de partidas", batch)

    def tools():      # PT4: ferramentas da conta
        page.get_by_role("tab", name="Ferramentas").click()
        page.wait_for_selector(".pt-account select option >> nth=1", state="attached", timeout=10000)
    take("ferramentas da conta", tools)

    def history():
        goto(page, base, "partidas")
        page.locator(".chips button", has_text="Teste").click()
        page.wait_for_timeout(300)
    take("Partidas com o filtro Teste", history)

    def opened():
        page.locator("a.mchip").first.click()
        page.wait_for_selector(".console-ev", timeout=15000)
        page.locator('[data-guide="replay.skip"]').click()
        page.locator(".console-ev.t-duelo").first.click()
        page.wait_for_timeout(400)
    take("partida de teste aberta em Partidas", opened)
    ctx.close()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:5173")
    ap.add_argument("--user", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--browser", default="msedge")
    ap.add_argument("--pages", default=",".join(PAGES))
    ap.add_argument("--widths", default="360,768,1440")
    ap.add_argument("--checks", default=",".join(CHECKS))
    ap.add_argument("--shots", action="store_true", help="salva uma captura de página inteira por página e largura")
    ap.add_argument("--actions", metavar="USUARIO_NOVO",
                    help="roda os fluxos com ação (baú, deck, replay, desmontar, guia) com esta conta de dev NOVA")
    ap.add_argument("--playtest", metavar="USUARIO_NOVO",
                    help="cria NOVO_<largura> como playtester (dev, DEBUG) e mede o modo playtester depois de usar")
    a = ap.parse_args()
    if a.playtest and a.playtest.startswith("e2e"):
        ap.error("--playtest cria contas: use um nome novo")
    if a.actions and a.actions.startswith("e2e"):
        ap.error("--actions gasta e cria coisas: use uma conta de dev nova, nunca a e2e159567")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    checks = set(a.checks.split(","))
    widths = [int(w) for w in a.widths.split(",")]
    rep = {"base": a.base, "user": a.user, "widths": widths, "pages": {}, "console_errors": []}

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=None if a.browser == "chromium" else a.browser)
        for w in widths:
            for motion in ([False, True] if "motion" in checks else [False]):
                ctx = browser.new_context(viewport={"width": w, "height": HEIGHTS.get(w, 900)}, device_scale_factor=1,
                                          locale="pt-BR", reduced_motion="reduce" if motion else "no-preference")
                page = ctx.new_page()
                page.on("console", lambda m, w=w: m.type == "error" and rep["console_errors"].append(
                    {"w": w, "url": page.url, "text": m.text}))
                # entrada (antes do login)
                page.goto(a.base + "/")
                page.wait_for_load_state("networkidle")
                page.evaluate(JS_COMMON)
                todo = [("entrada", None)] + [(p, p) for p in a.pages.split(",")]
                logged = False
                for label, pid in todo:
                    if pid is not None:
                        if not logged:
                            login(page, a.base, a.user)
                            logged = True
                        goto(page, a.base, pid)
                    key = f"{label} @{w}" + (" (movimento reduzido)" if motion else "")
                    rows = rep["pages"].setdefault(key, {})
                    if motion:
                        page.wait_for_timeout(1200)
                        rows["motion"] = page.evaluate(JS_MOTION)
                        continue
                    if a.shots:
                        # a página rola dentro de .main: solta a altura para a captura sair inteira
                        tag = page.add_style_tag(content="html,body,#root,.shell{height:auto!important}.main{overflow:visible!important}")
                        page.screenshot(path=out / f"{w}-{label}.png", full_page=True)
                        tag.evaluate("(e) => e.remove()")
                    if "overflow" in checks:
                        rows["overflow"] = page.evaluate(JS_OVERFLOW)
                    if "targets" in checks and w < 768:
                        rows["targets"] = page.evaluate(JS_TARGETS)
                    if "contrast" in checks:
                        rows["contrast"] = page.evaluate(JS_CONTRAST)
                    if "focus" in checks:
                        cl = page.evaluate(JS_CLICKABLES)
                        seq = focus_walk(page)
                        reached = {f["key"] for f in seq}
                        unreached = [c for c in cl["all"] if c["key"] not in reached and c["tabindex"] >= 0]
                        rows["focus"] = {"seq": seq, "noRole": cl["noRole"], "unreached": unreached}
                    if "dialogs" in checks:
                        scen = list(DIALOGS.get(label, []))
                        if pid == "inicio" and page.evaluate("() => !!document.querySelector('.menu-btn') && "
                                                             "getComputedStyle(document.querySelector('.menu-btn')).display !== 'none'"):
                            scen.append(MENU)
                        rows["dialogs"] = []
                        for lab, trig in scen:
                            goto(page, a.base, pid)
                            rows["dialogs"].append(dialog_trap(page, trig, lab))
                ctx.close()
        if a.actions:
            for w in widths:
                run_actions(browser, a.base, f"{a.actions}_{w}", w, rep)
        if a.playtest:
            for w in widths:
                run_playtest(browser, a.base, f"{a.playtest}_{w}", w, rep, checks)
        browser.close()

    (out / "checks.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "checks.md").write_text(summarize(rep), encoding="utf-8")
    print(f"{len(rep['pages'])} medições em {out} · {len(rep['console_errors'])} erros de console")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
