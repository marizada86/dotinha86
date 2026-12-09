import { useEffect, useLayoutEffect, useMemo, useReducer, useRef } from "react";
import Card from "./Card.jsx";
import ChestOpening from "./ChestOpening.jsx";
import PackOpening from "./PackOpening.jsx";
import { RARITIES, RARITY_LABEL, cardInfo } from "./api.js";
import { Glyph } from "./Icons.jsx";
import { OWN, ownUrl, reducedMotion } from "./ownArt.js";
import { initialOpening, openingTransition } from "./opening.js";
import { useDiamondBuy } from "./pages/VipShop.jsx";
import "./opening.css";

// A animação entrega os versos. Os botões das cartas revelam cada frente.
// A apresentação só lê as cartas já entregues pelo servidor.
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;
const CHEST_KIT_SKU = "dota86_perk_chest_kit";   // Melhoria do Baú: 1 Diamante libera Pular, Abrir todos, Virar todas e Quick abrir
const GUARD_MS = 400;     // depois que o botão principal muda de rótulo, cliques são ignorados (clique duplo)

export default function OpeningOverlay({ cat, batches, isNew, forgeCount = 0, openAll = false, skipChest = false, flipAll = false, ctx, startAll = false, onClose, onSettled, returnFocus }) {
  const N = batches.length;
  const batchLabel = batches.every((batch) => batch.chest) ? "baús" : "aberturas";
  const [{ index: i, stage, revealed }, dispatch] = useReducer(
    (state, action) => openingTransition(state, action, batches),
    startAll,
    (all) => initialOpening(reducedMotion(), all),
  );
  const root = useRef(null);
  const primary = useRef(null);
  const back = useRef(null);
  const body = useRef(null);
  const lockedAt = useRef(0);
  const lastLabel = useRef(null);
  const focusCard = useRef(null);
  const reported = useRef(false);
  const closed = useRef(false);
  const kit = useDiamondBuy(ctx, CHEST_KIT_SKU);
  const canBuy = !!ctx?.me?.vip_shop;      // sem a Loja VIP neste ambiente, o bloqueio só aponta a Bancada
  const batch = batches[i];
  const isLast = i === N - 1;
  const all = useMemo(() => batches.flatMap((b) => b.cards), [batches]);
  const bonuses = useMemo(() => new Set(batches.flatMap((b) => b.bonusId == null ? [] : [b.bonusId])), [batches]);
  const sorted = useMemo(() => all.slice().sort((a, b) => RARITIES.indexOf(b.rarity) - RARITIES.indexOf(a.rarity)), [all]);
  const animating = stage === "opening";
  const summaryNow = stage === "summary";
  const showAll = stage === "all" || summaryNow;
  const cards = summaryNow ? sorted : showAll ? all : batch.cards;
  const remaining = cards.filter((c) => !revealed.has(c.id)).length;
  const complete = !animating && remaining === 0;
  const settled = summaryNow || (complete && (showAll || isLast));
  const hasSummary = complete && isLast && N > 1 && !showAll;
  const mode = animating ? "skip" : !complete ? "reveal" : hasSummary ? "summary" : settled ? "close" : "next";
  const label = {
    skip: "Pular", next: `Próximo baú · ${i + 2} de ${N}`, summary: "Ver resumo", close: "Continuar",
  }[mode];
  useLayoutEffect(() => {
    if (lastLabel.current !== null && lastLabel.current !== label) lockedAt.current = Date.now();
    lastLabel.current = label;
  }, [label]);
  const locked = () => Date.now() - lockedAt.current < GUARD_MS;   // sem `disabled`: o botão não perde o foco
  const skipLocked = mode === "skip" && batch.chest && !skipChest;
  const chestView = showAll ? batches.every((b) => b.chest) : !!batch.chest;
  const flipShown = mode === "reveal" && chestView && (flipAll || canBuy);
  const unlock = () => { if (!kit.busy) kit.buy(); };
  const opened = () => dispatch({ type: "opened", index: i });
  const reportSettled = () => {
    if (reported.current) return;
    reported.current = true;
    onSettled?.();
  };
  const closeNow = () => {
    if (closed.current) return;
    closed.current = true;
    reportSettled();
    onClose(!settled);
  };
  const act = () => {
    if (locked()) return;
    if (skipLocked) { if (canBuy) unlock(); return; }
    if (mode === "close") closeNow();
    else if (mode === "skip") opened();
    else if (mode === "next" || mode === "summary") dispatch({ type: "continue", index: i, instant: reducedMotion() });
  };
  const leave = () => { if (mode === "skip" || mode === "close") act(); };

  useLayoutEffect(() => {
    back.current = document.activeElement;
    document.body.classList.add("opening-lock");
    return () => {
      document.body.classList.remove("opening-lock");
      // o foco volta no quadro seguinte: ao desmontar, quem abriu ainda está desativado (Loja ocupada)
      requestAnimationFrame(() => { const target = returnFocus ? returnFocus() : back.current; target?.focus?.({ preventScroll: true }); });
    };
  }, []);
  useLayoutEffect(() => {
    (body.current?.querySelector(".card-back") ?? primary.current ?? root.current)?.focus({ preventScroll: true });
  }, [stage, i]);
  useLayoutEffect(() => {
    if (!focusCard.current) return;
    (complete ? primary.current : focusCard.current)?.focus({ preventScroll: true });
    focusCard.current = null;
  }, [revealed, complete]);
  useEffect(() => { if (body.current) body.current.scrollTop = 0; }, [i, summaryNow]);
  useEffect(() => { if (settled) reportSettled(); }, [settled]); // eslint-disable-line react-hooks/exhaustive-deps

  const onKey = (e) => {
    if (e.repeat && ["Enter", " ", "Escape"].includes(e.key)) { e.preventDefault(); return; }   // tecla segurada não avança
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); closeNow(); return; }
    if (e.key !== "Tab") return;
    const f = [...root.current.querySelectorAll("button:not([disabled]), [href], input, select, [tabindex]:not([tabindex='-1'])")];
    if (!f.length) return;
    const first = f[0], last = f[f.length - 1];
    const active = document.activeElement;
    if (active?.classList.contains("opening-card")) {
      const direction = e.shiftKey ? Node.DOCUMENT_POSITION_PRECEDING : Node.DOCUMENT_POSITION_FOLLOWING;
      const ordered = e.shiftKey ? f.slice().reverse() : f;
      const next = ordered.find((el) => active.compareDocumentPosition(el) & direction);
      e.preventDefault();
      (next ?? (e.shiftKey ? last : first)).focus();
    } else if (e.shiftKey && active === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && active === last) { e.preventDefault(); first.focus(); }
  };

  const byR = RARITIES.slice().reverse().map((r) => [r, all.filter((c) => c.rarity === r).length]).filter(([, n]) => n);
  const fresh = isNew.size;
  const heading = settled || showAll ? `Você recebeu ${plural(all.length, "carta", "cartas")}`
    : animating ? N > 1 ? `Abrindo baú ${i + 1} de ${N}…` : "Abrindo…"
    : N > 1 ? `Baú ${i + 1} de ${N}` : batch.chest ? "Baú aberto" : "Pacote aberto";
  const live = batch.chest && !showAll;

  return (
    <div ref={root} className={`opening-ov ${stage}`} role="dialog" aria-modal="true" aria-label={batch.chest ? "Abertura de baú" : "Abertura de pacote"} tabIndex={-1}
      style={{ "--scene": `url(${ownUrl(OWN.scene.altar)})` }} onKeyDown={onKey}
      onClick={(e) => { if (e.target === e.currentTarget) leave(); }}>
      <section className={`opening-panel panel opening ${batch.chest || showAll ? "" : "pack"}`} data-guide="loja.opening">
        <header className="opening-head">
          <h3 aria-live="polite">{heading}</h3>
          <button type="button" className="ghost opening-x" onClick={closeNow} aria-label="Fechar"><Glyph id="close" size={18} /></button>
        </header>

        <div ref={body} className="opening-body" role="group" aria-label="Cartas da abertura">
          {live && <ChestOpening key={i} theme={batch.theme} size={animating ? 200 : 112} still={!animating} onOpen={opened} />}
          {!batch.chest && animating && <PackOpening key={i} onOpen={opened} />}
          {N > 1 && !showAll && (
            <ol className="starter-steps open-queue" aria-label="Fila de baús">
              {batches.map((_, k) => (
                <li key={k} className={k < i || (k === i && complete) ? "done" : k === i ? "next" : ""}>
                  {k < i || (k === i && complete) ? <span aria-hidden="true">✓</span> : <Glyph id="chest" size={14} />} Baú {k + 1}
                </li>
              ))}
            </ol>
          )}

          {!animating && (
            <div className="reveal">
              {cards.map((c, k) => (
                <div key={c.id} className="opening-card" tabIndex={-1} role="group"
                  aria-label={revealed.has(c.id) ? `${cardInfo(cat, c).name}, ${RARITY_LABEL[c.rarity]}` : undefined}>
                  {revealed.has(c.id)
                    ? <div className={`flip shown burst ${c.rarity} ${summaryNow ? "still" : ""}`}>
                        <Card cat={cat} card={c} isNew={isNew.has(c.id)} marks={bonuses.has(c.id) ? ["Carta bônus"] : undefined} />
                      </div>
                    : <button type="button" className={`card-back ${c.rarity}`}
                        aria-label={`Revelar carta ${k + 1} de ${cards.length}${c.rarity === "common" ? "" : `, ${RARITY_LABEL[c.rarity]}`}`}
                        onClick={(event) => {
                          focusCard.current = event.currentTarget.parentElement;
                          dispatch({ type: "reveal", id: c.id, index: i });
                        }}>
                        <span aria-hidden="true">86</span>
                        {c.rarity === "common" && <img src={ownUrl(OWN.journey.cardBack)} alt="" onError={(event) => { event.currentTarget.hidden = true; }} />}
                      </button>}
                </div>
              ))}
            </div>
          )}

          {settled && (
            <p className="summary">
              <b>{all.length}</b> {all.length === 1 ? "carta" : "cartas"}{N > 1 ? ` em ${N} ${batchLabel}` : ""}
              {bonuses.size > 0 && <> · <b>{bonuses.size}</b> {bonuses.size === 1 ? "carta bônus" : "cartas bônus"}</>}
              {fresh > 0 && <> · <span className="ok"><b>{fresh}</b> {fresh === 1 ? "nova" : "novas"} no álbum</span></>}
              {" · "}{byR.map(([r, n]) => `${n} ${RARITY_LABEL[r]}`).join(", ")}
              {forgeCount > 0 && <> · <Glyph id="anvil" size={14} /> +{forgeCount} {forgeCount === 1 ? "item forjável" : "itens forjáveis"} na Oficina</>}
            </p>
          )}
        </div>

        <footer className="opening-bar">
          {/* um só elemento: muda o rótulo, nunca o lugar */}
          {mode === "reveal" ? (
            <p className="opening-main small muted" aria-live="polite">
              Vire as cartas · {cards.length - remaining} de {cards.length}
            </p>
          ) : (
            <button ref={primary} type="button" className={`opening-main ${skipLocked ? "opening-locked" : "primary"} ${mode === "close" ? "opening-close" : ""}`}
              data-guide={mode === "close" ? "loja.opening-close" : undefined} aria-disabled={(skipLocked && !canBuy) || undefined} onClick={act}
              aria-label={skipLocked && canBuy ? "Pular: desbloquear a Melhoria do Baú por 1 Diamante" : undefined}>
              {skipLocked
                ? <><span><Glyph id="lock" size={12} /> Pular</span><small>{canBuy ? "1 Diamante" : "libere na Oficina › Bancada"}</small></>
                : <>{mode === "next" && <Glyph id="chest" size={16} />} {label}</>}
            </button>
          )}
          <div className="opening-tools">
            {flipShown && (flipAll
              ? <button type="button" className="ghost" onClick={() => {
                  focusCard.current = primary.current ?? root.current;
                  dispatch({ type: "flip", index: i });
                }}>Virar todas</button>
              : <button type="button" className="ghost opening-locked" onClick={unlock}
                  aria-label="Virar todas: desbloquear a Melhoria do Baú por 1 Diamante">
                  <span><Glyph id="lock" size={12} /> Virar todas</span><small>1 Diamante</small>
                </button>)}
            {!showAll && N > 1 && !isLast && (openAll
              ? <button type="button" className="ghost" onClick={() => dispatch({ type: "all" })}>Abrir todos</button>
              : canBuy
                ? <button type="button" className="ghost opening-locked" onClick={unlock}
                    aria-label="Abrir todos: desbloquear a Melhoria do Baú por 1 Diamante">
                    <span><Glyph id="lock" size={12} /> Abrir todos</span><small>1 Diamante</small>
                  </button>
                : <button type="button" className="ghost opening-locked" aria-disabled="true">
                    <span>Abrir todos</span><small>libere na Oficina › Bancada</small>
                  </button>)}
          </div>
        </footer>
      </section>
    </div>
  );
}
