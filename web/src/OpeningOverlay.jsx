import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import Card from "./Card.jsx";
import ChestOpening from "./ChestOpening.jsx";
import PackOpening from "./PackOpening.jsx";
import { RARITIES, RARITY_LABEL } from "./api.js";
import { Glyph } from "./Icons.jsx";
import { OWN, ownUrl, reducedMotion } from "./ownArt.js";
import "./opening.css";

// Abertura de baú em sobreposição (PLAN-DOTA86-022 A3/U2; bíblia §8): o Altar ao fundo, o baú abre, as cartas viram uma
// a uma (420 ms, 250 ms entre elas; Épica e Lendária param 600 ms antes). Vários baús viram uma FILA: um por vez, com
// "Próximo baú" e Pular; "Abrir todos" é a Melhoria "Mãos extras" (PLAN-028 B-003). Pular o baú é a Melhoria "Pular abertura"
// (SPEC-DOTA86-048); o pacote avulso é sempre pulável. Movimento reduzido mostra o resultado direto. Os baús já foram
// abertos no servidor: fechar a sobreposição nunca perde carta, só a revelação.
// Três faixas (PLAN-DOTA86-028 B-001): título e ✕ em cima, cartas no meio (só o meio rola) e a barra de ação embaixo,
// com UM botão principal sempre no mesmo lugar: Pular → Próximo baú → Continuar.
//   batches: [{ cards, chest, bonusId }]  (chest falso = pacote avulso: envelope de figurinhas, PackOpening.jsx)
const bestOf = (cards) => cards.reduce((r, c) => (RARITIES.indexOf(c.rarity) > RARITIES.indexOf(r) ? c.rarity : r), "common");
const slow = (c) => c.rarity === "epic" || c.rarity === "legendary";
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;
const GUARD_MS = 400;     // depois que o botão principal muda de rótulo, cliques são ignorados (clique duplo)

export default function OpeningOverlay({ cat, batches, isNew, forgeCount = 0, openAll = false, skipChest = false, startSummary = false, onClose, onSettled }) {
  const N = batches.length;
  const [i, setI] = useState(0);
  // movimento reduzido já nasce com o 1º resultado: sem troca de rótulo na montagem (a guarda não trava o 1º clique)
  const [phase, setPhase] = useState(() => (reducedMotion() ? "done" : "chest"));   // chest (baú ou pacote fechado) | deal | done | summary
  const [shown, setShown] = useState(() => (reducedMotion() ? batches[0].cards.length : 0));
  const [skipped, setSkipped] = useState(false);
  const timers = useRef([]);
  const root = useRef(null);
  const primary = useRef(null);
  const back = useRef(null);
  const body = useRef(null);
  const lockedAt = useRef(0);
  const lastLabel = useRef(null);
  const batch = batches[i];
  const isLast = i === N - 1;
  const all = useMemo(() => batches.flatMap((b) => b.cards), [batches]);
  const bonuses = useMemo(() => new Set(batches.flatMap((b) => b.bonusId == null ? [] : [b.bonusId])), [batches]);
  const sorted = useMemo(() => all.slice().sort((a, b) => RARITIES.indexOf(b.rarity) - RARITIES.indexOf(a.rarity)), [all]);
  const clear = () => { timers.current.forEach(clearTimeout); timers.current = []; };

  const finish = (idx) => setPhase(idx === N - 1 && N > 1 ? "summary" : "done");
  const deal = (idx) => {
    const cards = batches[idx].cards;
    setPhase("deal");
    let at = 0;
    cards.forEach((c, k) => {
      at += 250 + (slow(c) ? 600 : 0);
      timers.current.push(setTimeout(() => { setShown(k + 1); if (k + 1 === cards.length) finish(idx); }, at));
    });
  };
  const start = (idx) => {
    clear();
    setI(idx); setSkipped(false); setShown(0);
    const b = batches[idx];
    if (reducedMotion()) { setShown(b.cards.length); finish(idx); return; }
    setPhase("chest");
  };
  useEffect(() => { if (startSummary) { setSkipped(true); setPhase("summary"); } else start(0); return clear; }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const skip = () => { clear(); setSkipped(true); setShown(batch.cards.length); finish(i); };
  const toSummary = () => { clear(); setSkipped(true); setPhase("summary"); };
  const next = () => start(i + 1);
  const settled = phase === "summary" || (phase === "done" && isLast);
  const mode = settled ? "close" : phase === "done" ? "next" : "skip";
  const label = mode === "close" ? "Continuar" : mode === "next" ? `Próximo baú · ${i + 2} de ${N}` : "Pular";
  useLayoutEffect(() => {
    if (lastLabel.current !== null && lastLabel.current !== label) lockedAt.current = Date.now();
    lastLabel.current = label;
  }, [label]);
  const locked = () => Date.now() - lockedAt.current < GUARD_MS;   // sem `disabled`: o botão não perde o foco
  const skipLocked = mode === "skip" && batch.chest && !skipChest;
  const act = () => { if (locked() || skipLocked) return; if (mode === "close") onClose(); else if (mode === "next") next(); else skip(); };
  // Esc e clique fora: pulam só o baú atual (com a Melhoria); entre um baú e outro não fazem nada; no fim, fecham
  const leave = () => { if (mode !== "next") act(); };
  // ✕: fecha a qualquer momento; o argumento avisa que havia carta sem revelar
  const closeNow = () => { clear(); if (!settled) onSettled?.(); onClose(!settled); };

  // foco: entra no botão de pular, vai ao botão principal ao terminar e volta a quem abriu
  useEffect(() => { back.current = document.activeElement; document.body.classList.add("opening-lock"); return () => { document.body.classList.remove("opening-lock"); back.current?.focus?.(); }; }, []);
  useEffect(() => { (primary.current ?? root.current)?.focus({ preventScroll: true }); }, [phase, i]);
  const summaryNow = phase === "summary";
  useEffect(() => { if (body.current) body.current.scrollTop = 0; }, [i, summaryNow]);
  useEffect(() => { if (settled) onSettled?.(); }, [settled]); // eslint-disable-line react-hooks/exhaustive-deps

  const onKey = (e) => {
    if (e.repeat && ["Enter", " ", "Escape"].includes(e.key)) { e.preventDefault(); return; }   // tecla segurada não avança
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); leave(); return; }
    if (e.key !== "Tab") return;
    const f = [...root.current.querySelectorAll("button:not([disabled]), [href], input, select, [tabindex]:not([tabindex='-1'])")];
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  };

  const showAll = phase === "summary";
  const cards = showAll ? sorted : batch.cards;
  const total = showAll ? all.length : batch.cards.length;
  const rarityNow = bestOf(batch.cards);
  const byR = RARITIES.slice().reverse().map((r) => [r, all.filter((c) => c.rarity === r).length]).filter(([, n]) => n);
  const fresh = isNew.size;
  const heading = settled || showAll ? `Você recebeu ${plural(all.length, "carta", "cartas")}`
    : phase === "done" ? `Baú ${i + 1} de ${N} · ${plural(total, "carta", "cartas")}`
    : N > 1 ? `Abrindo… baú ${i + 1} de ${N}` : "Abrindo…";
  const live = batch.chest && !showAll;

  return (
    <div ref={root} className={`opening-ov ${phase}`} role="dialog" aria-modal="true" aria-label={batch.chest ? "Abertura de baú" : "Abertura de pacote"} tabIndex={-1}
      style={{ "--scene": `url(${ownUrl(OWN.scene.altar)})` }} onKeyDown={onKey}
      onClick={(e) => { if (e.target === e.currentTarget) leave(); }}>
      <section className={`opening-panel panel opening ${batch.chest ? "" : "pack"}`} aria-live="polite" data-guide="loja.opening">
        <header className="opening-head">
          <h3>{heading}</h3>
          <button type="button" className="ghost opening-x" onClick={closeNow} aria-label="Fechar"><Glyph id="close" size={18} /></button>
        </header>

        <div ref={body} className="opening-body" role="group" aria-label="Cartas da abertura">
          {live && <ChestOpening rarity={rarityNow} size={phase === "chest" ? 200 : 112} replayKey={i} still={skipped}
            onOpen={() => { if (phase === "chest") deal(i); }} />}
          {!batch.chest && phase === "chest" && <PackOpening key={i} onOpen={() => deal(i)} />}
          {N > 1 && !showAll && (
            <ol className="starter-steps open-queue" aria-label="Fila de baús">
              {batches.map((_, k) => (
                <li key={k} className={k < i || (k === i && phase === "done") ? "done" : k === i ? "next" : ""}>
                  {k < i || (k === i && phase === "done") ? <span aria-hidden="true">✓</span> : <Glyph id="chest" size={14} />} Baú {k + 1}
                </li>
              ))}
            </ol>
          )}

          {(phase !== "chest" || showAll) && (
            <div className="reveal">
              {cards.map((c, k) => (k < (showAll ? cards.length : shown)
                ? <div key={c.id} className={`flip shown burst ${c.rarity} ${showAll || skipped ? "still" : ""}`}>
                    <Card cat={cat} card={c} isNew={isNew.has(c.id)} marks={bonuses.has(c.id) ? ["Carta bônus"] : undefined} />
                  </div>
                : <div key={c.id} className="card-back" aria-label="carta virada"><span>86</span></div>))}
            </div>
          )}

          {(settled || showAll) && (
            <p className="summary">
              <b>{all.length}</b> {all.length === 1 ? "carta" : "cartas"}{N > 1 ? ` em ${N} baús` : ""}
              {bonuses.size > 0 && <> · <b>{bonuses.size}</b> {bonuses.size === 1 ? "carta bônus" : "cartas bônus"}</>}
              {fresh > 0 && <> · <span className="ok"><b>{fresh}</b> {fresh === 1 ? "nova" : "novas"} no álbum</span></>}
              {" · "}{byR.map(([r, n]) => `${n} ${RARITY_LABEL[r]}`).join(", ")}
              {forgeCount > 0 && <> · <Glyph id="anvil" size={14} /> +{forgeCount} {forgeCount === 1 ? "item forjável" : "itens forjáveis"} na Oficina</>}
            </p>
          )}
        </div>

        <footer className="opening-bar">
          {/* um só elemento: muda o rótulo, nunca o lugar */}
          <button ref={primary} type="button" className={`opening-main ${skipLocked ? "opening-locked" : "primary"} ${mode === "close" ? "opening-close" : ""}`}
            data-guide={mode === "close" ? "loja.opening-close" : undefined} aria-disabled={skipLocked || undefined} onClick={act}>
            {skipLocked
              ? <><span><Glyph id="lock" size={12} /> Pular</span><small>libere na Oficina › Bancada</small></>
              : <>{mode === "next" && <Glyph id="chest" size={16} />} {label}</>}
          </button>
          {mode !== "close" && N > 1 && !isLast && (openAll
            ? <button type="button" className="ghost opening-side" onClick={toSummary}>Abrir todos</button>
            : <button type="button" className="ghost opening-side opening-locked" aria-disabled="true">
                <span>Abrir todos</span><small>libere na Oficina › Bancada</small>
              </button>)}
        </footer>
      </section>
    </div>
  );
}
