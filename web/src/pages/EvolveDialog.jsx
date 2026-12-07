import { useEffect, useRef, useState } from "react";
import Card from "../Card.jsx";
import { RARITY_LABEL, api, cardInfo, levelCap } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { cardRate, pts } from "../sponsorship.js";
import { fusionGain, next } from "./workshop/Fusion.jsx";
import { Frags } from "./workshop/Row.jsx";
import { confirmXpLoss } from "./workshop/XpLoss.jsx";
import { TRAIN_STEPS, levelFromXp, levelsUp, xpToNext } from "./workshop/plan.js";

// A janela que abre ao tocar na carta (PLAN-DOTA86-066 U3): primeiro a carta aberta; Evoluir mostra treino e fusão DESTA cópia. No celular é uma folha de baixo.
export default function EvolveDialog({ ctx, card, partner, run, working, error, onClose, onFused }) {
  const { me, cat } = ctx;
  const ref = useRef(null);
  // a carta grande só entra com a janela já aberta: a foto precisa de tamanho para enquadrar o rosto ao carregar
  const [shown, setShown] = useState(false);
  useEffect(() => { if (!ref.current.open) ref.current.showModal(); setShown(true); }, []);
  const [evolving, setEvolving] = useState(false);
  const body = useRef(null);
  useEffect(() => { if (evolving) body.current.querySelector(".evolve-section button:not([disabled])")?.focus(); }, [evolving]);
  const [done, setDone] = useState("");                    // o aviso do app fica atrás da janela: o retorno do treino aparece aqui
  const name = cardInfo(cat, card).name;
  const perFrag = me.prices.training_xp_per_fragment;
  const daily = me.prices.daily_training_xp;
  const { xp_per_level_step: step, max_level: max } = cat.rules;
  const cap = levelCap(card.rarity, cardInfo(cat, card).required, cat.rules);
  const bar = xpToNext(card, step, max);
  const left = daily - (card.trained_today ?? 0);
  const blocked = (f) => (me.fragments < f ? "faltam Fragmentos" : f * perFrag > left ? `passa do limite de hoje (restam ${left} XP)` : "");
  const reasons = TRAIN_STEPS.reduce((m, f) => {
    const why = blocked(f);
    if (why) (m[why] ??= []).push(f);
    return m;
  }, {});
  const to = next(card.rarity);
  const price = to ? me.prices.fusion[to] : 0;
  const fuse = async () => {
    if (!(await confirmXpLoss(ctx, [card, partner]))) return;
    let made = null;
    await run(async () => { made = await api("combat/fuse", { a: card.id, b: partner.id }); }, `${name} agora é ${RARITY_LABEL[to]}`);
    if (made) onFused({ a: card, b: partner, made });
  };

  return (
    <dialog ref={ref} className="modal evolve" aria-labelledby="evolve-title" onClose={onClose}>
      <header className="evolve-head">
        <h2 id="evolve-title">{name} · {RARITY_LABEL[card.rarity]}</h2>
        <button type="button" className="ghost icon" aria-label="Fechar" onClick={() => ref.current.close()}><Glyph id="close" size={18} /></button>
      </header>
      {error && <div className="error" role="alert">{error}</div>}
      {!evolving ? (
        <div className="evolve-view">
          {shown && (
            <Card size="l" cat={cat} card={card}>
              <div className="evolve-actions">
                {me.sponsorship && <span className="small card-sponsor">Patrocínio: +{pts(cardRate(me.sponsorship.rates, card.kind, card.rarity))}/dia</span>}
                {levelsUp(card) || partner
                  ? <button type="button" className="primary" onClick={() => setEvolving(true)}>Evoluir</button>
                  : <span className="small muted">Pro-player Comum não sobe de nível: falta um par igual para fundir.</span>}
              </div>
            </Card>
          )}
        </div>
      ) : (
      <div ref={body} className={`evolve-body ${working ? "wk-busy" : ""}`} aria-busy={working || undefined}>
        <div className="evolve-card"><Card cat={cat} card={card} /></div>
        <div className="evolve-info">
          <span><b>Nível {card.level}</b> <span className="muted">de {cap}{card.level >= cap ? " (no teto)" : ""}</span></span>
          {levelsUp(card) ? (
            <>
              <span className="bar xp" aria-hidden="true"><i style={{ width: bar ? `${Math.min(100, (100 * bar.have) / bar.need)}%` : "100%" }} /></span>
              <span className="small muted">{bar ? `${bar.have}/${bar.need} XP para o nv ${card.level + 1}` : "nível máximo"}</span>
              <span className="small muted">Treino de hoje: {card.trained_today ?? 0}/{daily} XP</span>
            </>
          ) : <span className="small muted">Pro-player Comum não sobe de nível. Funda para uma Rara.</span>}
          {me.sponsorship && <span className="small card-sponsor">Patrocínio: +{pts(cardRate(me.sponsorship.rates, card.kind, card.rarity))}/dia</span>}
        </div>

        {levelsUp(card) && (
          <section className="evolve-section" aria-label="Treinar">
            <h3>Treinar</h3>
            <div className="train-opts">
              {TRAIN_STEPS.map((f) => {
                const gain = f * perFrag;
                const lv = levelFromXp(card.xp + gain, step, max);
                return (
                  <button key={f} type="button" disabled={!!blocked(f) || working}
                    onClick={() => { setDone(""); run(async () => { await api("combat/train", { card: card.id, fragments: f }); setDone(`+${gain} XP`); }, `+${gain} XP · ${name}`); }}>
                    <span><span className="sr-only">Gastar </span><Frags value={f} /></span>
                    <small>+{gain} XP · nv {card.level} → {lv}{lv > cap ? ` (teto ${cap})` : ""}</small>
                  </button>
                );
              })}
            </div>
            <span className="small evolve-done" role="status">{done}</span>
            {Object.entries(reasons).map(([why, list]) => <span key={why} className="small muted">{list.length > 1 ? `${list.slice(0, -1).join(", ")} e ${list[list.length - 1]}` : list[0]}: {why}</span>)}
          </section>
        )}

        <section className="evolve-section" aria-label="Fundir">
          <h3>Fundir</h3>
          {!to ? <span className="small muted">Já é Lendária.</span>
            : !partner ? <span className="small muted">Falta outra cópia igual, fora de deck e sem trava (esta também precisa estar livre).</span>
              : (
                <>
                  <span className="small">2 × {RARITY_LABEL[card.rarity]} → 1 <b>{RARITY_LABEL[to]}</b> · <span className="muted">{fusionGain(cat, card, partner)}</span></span>
                  <button type="button" disabled={me.fragments < price || working} onClick={fuse}>Fundir · <Frags value={price} /></button>
                  {me.fragments < price && <span className="small muted">faltam {price - me.fragments} Fragmentos</span>}
                </>
              )}
        </section>
      </div>
      )}
    </dialog>
  );
}
