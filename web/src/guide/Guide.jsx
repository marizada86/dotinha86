// Modo tutorial (PLAN-DOTA86-010 §1.2, SPEC-DOTA86-011 G1): provedor + Holofote + Balão de guia.
// O tutorial roda por cima da interface real: escurece a tela, recorta o alvo (`data-guide`) e explica num balão.
// Avança quando o jogador faz a ação (clique no alvo), chega à página certa ou aperta Próximo.
// Esc, Sair ou trocar de página fecham a qualquer momento (GT3). Nunca confirma nada pelo jogador (GT5).
import { createContext, useCallback, useContext, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { taskById } from "./tasks.js";
import { sectionOf } from "../sections.js";
import "./guide.css";

const GuideCtx = createContext(null);
// Avisa as telas (Início, lateral do Guia) que o progresso do guia mudou.
export const GUIDE_CHANGED = "guide:changed";
const changed = () => window.dispatchEvent(new Event(GUIDE_CHANGED));
export const useGuide = () => useContext(GuideCtx);

const PAD = 8;           // folga do recorte em volta do alvo
const GAP = 14;          // distância do balão ao recorte
const SHEET_BELOW = 640; // abaixo disso o balão vira folha inferior (como o seletor de carta)
const SHEET_SPACE = 260; // altura reservada para a folha inferior ao rolar o alvo no celular
const WAIT_MS = 900;    // tempo esperando o alvo aparecer antes de mostrar o balão no centro
const SETTLE_MS = 1500; // tempo em que o tutorial ainda corrige a rolagem se o layout mudar

const pageOf = () => window.location.hash.replace(/^#\/?/, "").split("?")[0] || "inicio";
// passo do menu: qualquer aba da seção já satisfaz (quem está em Conquistas não precisa voltar à Comunidade)
const routeDone = (step) => Boolean(step?.advance?.route)
  && (step.advance.route === pageOf() || (step.target?.startsWith("nav.") && step.advance.route === sectionOf(pageOf())));
const isClick = (step) => Boolean(step?.advance?.click);

function visible(el) {
  if (!el) return false;
  const r = el.getBoundingClientRect();
  if (r.width === 0 || r.height === 0 || r.right <= 0 || r.left >= window.innerWidth) return false;
  return getComputedStyle(el).visibility !== "hidden";
}

// Alvo do passo: 1º elemento visível com a marca; `within` escolhe um filho. Item do menu escondido (celular)
// aponta para o botão do menu.
export function findTarget(step) {
  if (!step?.target) return { el: null };
  const all = [...document.querySelectorAll(`[data-guide="${step.target}"]`)];
  let el = all.find(visible) ?? null;
  if (!el) {
    // alvo que existe mas está fora da tela numa barra rolável (ex.: a aba Coleções no celular): rola até ele
    const clipped = all.find((n) => {
      const r = n.getBoundingClientRect();
      return r.width > 0 && r.height > 0 && getComputedStyle(n).visibility !== "hidden";
    });
    if (clipped) {
      clipped.scrollIntoView({ inline: "center", block: "nearest", behavior: "auto" });
      el = all.find(visible) ?? null;
    }
  }
  if (el && step.within) el = [...el.querySelectorAll(step.within)].find(visible) ?? el;
  if (!el && step.target.startsWith("nav.")) {
    const menu = document.querySelector('[data-guide="nav.menu"]');
    if (visible(menu)) return { el: menu, via: "menu" };
  }
  return { el };
}

export function GuideProvider({ children }) {
  const [run, setRun] = useState(null);                       // { task, i, page }
  const runRef = useRef(run);
  runRef.current = run;

  const stop = useCallback(() => setRun(null), []);

  // vai para o passo j, pulando passos de rota já satisfeitos na direção do movimento
  const goTo = useCallback((task, j, dir) => {
    while (j >= 0 && j < task.steps.length && routeDone(task.steps[j])) j += dir;
    if (j >= task.steps.length) {
      setRun(null);
      // roteiro concluído: tarefas de leitura passam a contar como feitas no servidor (G2)
      if (task.id !== "demo") api("guide", { seen: task.id }).then(changed, () => {});
      return;
    }
    if (j < 0) return;                                         // nada antes: fica onde está
    setRun({ task, i: j, page: pageOf() });
  }, []);

  const start = useCallback((id) => {
    const task = taskById(id);
    if (task) goTo(task, 0, 1);
  }, [goTo]);
  const move = useCallback((dir) => {
    const r = runRef.current;
    if (r) goTo(r.task, r.i + dir, dir);
  }, [goTo]);

  // troca de página: avança se era o que o passo pedia; senão sai do tutorial (§1.3).
  // Lê o hash no próximo ciclo para respeitar a guarda de "alterações não salvas", que pode desfazer a troca.
  useEffect(() => {
    const on = () => setTimeout(() => {
      const r = runRef.current;
      if (!r) return;
      const page = pageOf();
      if (page === r.page) return;
      if (r.task.steps[r.i].advance?.route === page) goTo(r.task, r.i + 1, 1);
      else setRun(null);
    }, 0);
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, [goTo]);

  const value = useMemo(() => ({ start, stop, active: run?.task.id ?? null }), [start, stop, run]);
  return (
    <GuideCtx.Provider value={value}>
      {children}
      {run && <Coachmark key={`${run.task.id}:${run.i}`} task={run.task} i={run.i} move={move} stop={stop} />}
    </GuideCtx.Provider>
  );
}

// ---------------------------------------------------------------- Holofote + Balão
function sameRect(a, b) {
  return a === b || (a && b && a.x === b.x && a.y === b.y && a.w === b.w && a.h === b.h);
}

function Coachmark({ task, i, move, stop }) {
  const step = task.steps[i];
  const last = i === task.steps.length - 1;
  const [found, setFound] = useState({ el: null });
  const [rect, setRect] = useState(null);
  const [waited, setWaited] = useState(!step.target);
  const [size, setSize] = useState({ w: 360, h: 180 });
  const [vw, setVw] = useState(window.innerWidth);
  const balloon = useRef(null);
  const primary = useRef(null);
  const scrolled = useRef(false);
  const opened = useRef(Date.now());

  // acompanha o alvo (aparece depois de um pedido, muda de lugar com a rolagem e o layout)
  useEffect(() => {
    const tick = () => {
      const f = findTarget(step);
      setFound((o) => (o.el === f.el && o.via === f.via ? o : f));
      setVw(window.innerWidth);
      if (!f.el) { setRect(null); return; }
      // rola o alvo para a área visível; nos primeiros SETTLE_MS confere de novo, porque o conteúdo que carrega
      // depois (ex.: cartas da Fusão) pode empurrar o alvo para baixo da folha do balão (G4, GUIDE-r3)
      if (!scrolled.current || Date.now() - opened.current < SETTLE_MS) {
        scrolled.current = true;
        const r0 = f.el.getBoundingClientRect();
        const sheet = window.innerWidth < SHEET_BELOW;
        // no celular a folha do balão ocupa a parte de baixo: o alvo precisa ficar acima dela
        const floor = window.innerHeight - (sheet ? SHEET_SPACE : 24);
        if (r0.top < 72 || Math.min(r0.bottom, r0.top + 120) > floor) {
          f.el.scrollIntoView({ block: sheet ? "start" : "center", behavior: "auto" });
        }
      }
      const r = f.el.getBoundingClientRect();
      const n = { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) };
      setRect((o) => (sameRect(o, n) ? o : n));
    };
    tick();
    const h = setInterval(tick, 120);
    const t = setTimeout(() => setWaited(true), WAIT_MS);
    return () => { clearInterval(h); clearTimeout(t); };
  }, [step]);

  // passo de clique: avança depois que o clique chega ao jogo (a ação acontece de verdade)
  const el = found.el;
  const via = found.via;
  const disabled = Boolean(el?.disabled);
  useEffect(() => {
    if (!el || !isClick(step) || via) return undefined;
    const on = (e) => { if (el.contains(e.target)) setTimeout(() => move(1), 0); };
    document.addEventListener("click", on, true);
    return () => document.removeEventListener("click", on, true);
  }, [el, via, step, move]);

  // foco: no passo de clique, o alvo (Enter/Espaço fazem a ação); nos outros, o botão Próximo
  const needsNext = step.advance === "next" || disabled || (!el && waited);
  useEffect(() => {
    if (needsNext) primary.current?.focus({ preventScroll: true });
    else if (el && isClick(step)) el.focus?.({ preventScroll: true });
  }, [el, needsNext, step]);

  // teclado: Esc sai; → avança (só quando não é passo de ação); ← volta.
  // Tab fica preso no balão; no passo de ação alterna entre o alvo e o balão (F9 da UI-r7, U1).
  useEffect(() => {
    const on = (e) => {
      if (document.querySelector("dialog[open]")) return;      // modal do jogo aberto: o teclado é dele
      if (e.key === "Tab") {
        const list = [...(balloon.current?.querySelectorAll("button:not([disabled])") ?? [])];
        if (el && (isClick(step) || via)) list.unshift(el);
        if (!list.length) return;
        e.preventDefault();
        const k = list.indexOf(document.activeElement);
        const n = e.shiftKey ? (k <= 0 ? list.length - 1 : k - 1) : (k + 1) % list.length;
        list[n].focus({ preventScroll: true });
        return;
      }
      if (e.key === "Escape") { e.preventDefault(); stop(); }
      else if (e.key === "ArrowRight" && needsNext) { e.preventDefault(); move(1); }
      else if (e.key === "ArrowLeft" && i > 0) { e.preventDefault(); move(-1); }
    };
    window.addEventListener("keydown", on);
    return () => window.removeEventListener("keydown", on);
  }, [needsNext, i, move, stop, el, via, step]);

  useLayoutEffect(() => {
    const b = balloon.current;
    if (!b) return;
    const n = { w: b.offsetWidth, h: b.offsetHeight };
    setSize((o) => (o.w === n.w && o.h === n.h ? o : n));
  });

  const hole = rect && { x: rect.x - PAD, y: rect.y - PAD, w: rect.w + 2 * PAD, h: rect.h + 2 * PAD };
  const sheet = vw < SHEET_BELOW;
  const pos = placeBalloon(hole, size, sheet, step.placement);
  const showBalloon = Boolean(hole) || waited;
  const lost = !el && waited && step.target;
  // a partida por lutas tem textos próprios (step.fights), usados quando a batalha está na tela
  const shown = step.fights && document.querySelector('[data-guide-engine="fights"]') ? { ...step, ...step.fights } : step;
  const title = shown.title ?? task.title;

  return (
    <div className="guide-layer" data-guide-run={task.id} data-guide-step={i} data-guide-target={step.target ?? ""} data-guide-via={via ?? ""}>
      <Spotlight hole={hole} />
      <Blockers hole={hole} passThrough={(isClick(step) && !disabled) || Boolean(step.advance?.route) || via === "menu"} />
      {showBalloon && (
        <section ref={balloon} className={`guide-balloon ${sheet ? "sheet" : ""} ${pos.side ?? "center"}`}
          style={sheet ? undefined : { left: pos.left, top: pos.top }} role="dialog" aria-modal={isClick(step) ? "false" : "true"}
          aria-labelledby="guide-title" aria-describedby="guide-text">
          {!sheet && pos.side && <span className="guide-arrow" style={pos.arrow} aria-hidden="true" />}
          <div className="guide-card">
          <header className="guide-head">
            <h2 id="guide-title">{title}</h2>
            <span className="guide-count">{i + 1}/{task.steps.length}</span>
          </header>
          <div aria-live="polite">
            {via === "menu" && <p className="guide-via small"><Glyph id="menu" size={14} /> No celular, abra o menu primeiro.</p>}
            <p id="guide-text" className="guide-text">{shown.text}</p>
            {lost && <p className="small muted">Este elemento não está na tela agora. Use Próximo para seguir.</p>}
            {disabled && isClick(step) && <p className="small muted">O botão está desativado agora; use Próximo para seguir.</p>}
          </div>
          {step.figure && FIGURES[step.figure] && <figure className="guide-figure">{FIGURES[step.figure]}</figure>}
          <footer className="guide-actions">
            <button type="button" className="ghost small" disabled={i === 0} onClick={() => move(-1)}>Voltar</button>
            <button type="button" className="ghost small" onClick={stop}>Sair do tutorial</button>
            <span className="spacer" />
            {needsNext
              ? <button ref={primary} type="button" className="primary small" onClick={() => move(1)}>{last ? "Concluir" : "Próximo"}</button>
              : <span className="small guide-hint"><Glyph id="swords" size={12} /> Clique no destaque</span>}
          </footer>
          </div>
        </section>
      )}
    </div>
  );
}

// recorte com chanfro (bíblia §4) desenhado como furo num retângulo (fill-rule evenodd)
function cut({ x, y, w, h }, c = 6) {
  return `M${x + c} ${y}H${x + w - c}L${x + w} ${y + c}V${y + h - c}L${x + w - c} ${y + h}H${x + c}L${x} ${y + h - c}V${y + c}Z`;
}
function Spotlight({ hole }) {
  const W = window.innerWidth;
  const H = window.innerHeight;
  return (
    <svg className="guide-spot" width={W} height={H} viewBox={`0 0 ${W} ${H}`} aria-hidden="true">
      <path className="guide-dim" fillRule="evenodd" d={`M0 0H${W}V${H}H0Z${hole ? cut(hole) : ""}`} />
      {hole && <path className="guide-ring" d={cut(hole)} />}
    </svg>
  );
}

// bloqueiam o clique fora do recorte; no passo de leitura bloqueiam também o recorte
function Blockers({ hole, passThrough }) {
  if (!hole) return <div className="guide-block" style={{ inset: 0 }} />;
  const { x, y, w, h } = hole;
  return (
    <>
      <div className="guide-block" style={{ left: 0, top: 0, right: 0, height: Math.max(0, y) }} />
      <div className="guide-block" style={{ left: 0, top: y + h, right: 0, bottom: 0 }} />
      <div className="guide-block" style={{ left: 0, top: y, width: Math.max(0, x), height: h }} />
      <div className="guide-block" style={{ left: x + w, top: y, right: 0, height: h }} />
      {!passThrough && <div className="guide-block" style={{ left: x, top: y, width: w, height: h }} />}
    </>
  );
}

// posição do balão: abaixo, acima, à direita ou à esquerda do recorte, o que couber; senão no centro
export function placeBalloon(hole, size, sheet, prefer) {
  if (sheet || !hole) return { side: null, left: Math.max(12, (window.innerWidth - size.w) / 2), top: Math.max(12, (window.innerHeight - size.h) / 2) };
  const W = window.innerWidth;
  const H = window.innerHeight;
  const clampX = (v) => Math.min(Math.max(12, v), W - size.w - 12);
  const clampY = (v) => Math.min(Math.max(12, v), H - size.h - 12);
  const cx = hole.x + hole.w / 2;
  const cy = hole.y + hole.h / 2;
  const fits = {
    bottom: hole.y + hole.h + GAP + size.h < H - 12,
    top: hole.y - GAP - size.h > 12,
    right: hole.x + hole.w + GAP + size.w < W - 12,
    left: hole.x - GAP - size.w > 12,
  };
  const order = [prefer, "bottom", "top", "right", "left"].filter(Boolean);
  const side = order.find((s) => fits[s]);
  if (!side) return { side: null, left: clampX(cx - size.w / 2), top: H - size.h - 12 };
  if (side === "bottom" || side === "top") {
    const left = clampX(cx - size.w / 2);
    const top = side === "bottom" ? hole.y + hole.h + GAP : hole.y - GAP - size.h;
    return { side, left, top, arrow: { left: Math.min(Math.max(16, cx - left - 7), size.w - 30) } };
  }
  const top = clampY(cy - size.h / 2);
  const left = side === "right" ? hole.x + hole.w + GAP : hole.x - GAP - size.w;
  return { side, left, top, arrow: { top: Math.min(Math.max(16, cy - top - 7), size.h - 30) } };
}

// Figuras do balão: conceitos que não estão na tela naquele momento, com glifos e tokens da bíblia.
const FIGURES = {
  phases: (
    <div className="guide-phases" role="img" aria-label="Poder = early + mid + late">
      {[["tower-1", "Early"], ["tower-2", "Mid"], ["tower-3", "Late"]].map(([g, l], k) => (
        <span key={g} className="guide-phase">
          {k > 0 && <b className="guide-op" aria-hidden="true">+</b>}
          <span className="guide-chip"><Glyph id={g} size={16} /> {l}</span>
        </span>
      ))}
      <b className="guide-op" aria-hidden="true">=</b>
      <span className="guide-chip gold">Poder</span>
    </div>
  ),
};

// Balão estático para o guia vivo (#/biblia): mesmo visual, sem overlay.
export function BalloonSample({ title, count, text, figure }) {
  return (
    <section className="guide-balloon static bottom" aria-label="Exemplo de balão de guia">
      <span className="guide-arrow" style={{ left: 40 }} aria-hidden="true" />
      <div className="guide-card">
      <header className="guide-head"><h2>{title}</h2><span className="guide-count">{count}</span></header>
      <p className="guide-text">{text}</p>
      {figure && FIGURES[figure] && <figure className="guide-figure">{FIGURES[figure]}</figure>}
      <footer className="guide-actions">
        <button type="button" className="ghost small">Voltar</button>
        <button type="button" className="ghost small">Sair do tutorial</button>
        <span className="spacer" />
        <button type="button" className="primary small">Próximo</button>
      </footer>
      </div>
    </section>
  );
}

// Progresso do guia calculado no servidor (GET /api/guide). Recarrega quando um roteiro termina e quando o
// jogador volta para a página (o estado do jogo pode ter mudado).
export function useGuideProgress() {
  const [progress, setProgress] = useState(null);
  const load = useCallback(() => api("guide").then(setProgress, () => {}), []);
  useEffect(() => {
    load();
    window.addEventListener(GUIDE_CHANGED, load);
    return () => window.removeEventListener(GUIDE_CHANGED, load);
  }, [load]);
  const post = useCallback((body) => api("guide", body).then(setProgress, () => {}), []);
  return { progress, reload: load, post };
}
