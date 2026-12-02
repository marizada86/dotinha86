import { useEffect, useMemo, useRef, useState } from "react";
import Card from "../Card.jsx";
import { KIND_LABEL, RARITIES, RARITY_LABEL, api, vipCap } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { CardPicker, Coin, DayCounter } from "../ui.jsx";
import HelpLink from "../guide/HelpLink.jsx";

// Loja (Pontos): baús e carta avulsa (PLAN-DOTA86-008 §2.4, SPEC-DOTA86-009 fase 5).
// Abertura como momento (bíblia §8): baú treme → abre com a luz da maior raridade → cartas viradas → cada uma vira
// em 420 ms, 250 ms entre elas; Épica e Lendária param 600 ms antes. Pular sempre; movimento reduzido = direto.
const reduced = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
// Pacote inicial (PLAN-DOTA86-013, D1): 5 baús comuns aleatórios; me.starter.next é o número do próximo (1–5).
const POSITIONS = [1, 2, 3, 4, 5];
const best = (cards) => cards.reduce((r, c) => (RARITIES.indexOf(c.rarity) > RARITIES.indexOf(r) ? c.rarity : r), "common");

// Sorte acumulada (PLAN-DOTA86-019 B-002): quantas cartas de baú faltam para a garantia, que vira a 1ª carta do próximo baú.
const pityText = (x) => (x.due ? "garantida na 1ª carta do próximo baú" : `faltam ${x.need - x.have} cartas para a garantia`);

export default function Shop({ ctx }) {
  const { me, cat, refresh, notify, confirm } = ctx;
  const t = me.today;
  const [owned, setOwned] = useState(null);       // Set "kind:card_id" antes da abertura (selo NOVA)
  const [found, setFound] = useState(new Set());  // itens já descobertos
  const [forgeable, setForgeable] = useState(new Set());
  const [opening, setOpening] = useState(null);   // { cards, phase: "shake" | "deal" | "done", shown, isNew: Set }
  const [picker, setPicker] = useState(null);     // kind
  const [error, setError] = useState("");
  const [themePos, setThemePos] = useState(1);
  const timers = useRef([]);

  const loadOwned = async () => {
    const [cs, forge] = await Promise.all([api("collection"), api("combat/forge")]);
    setOwned(new Set(cs.map((c) => `${c.kind}:${c.card_id}`)));
    setFound(new Set(forge.items.filter((i) => i.discovered).map((i) => i.item_id)));
    setForgeable(new Set(forge.items.filter((i) => i.forgeable).map((i) => i.item_id)));
  };
  useEffect(() => { loadOwned().catch((e) => setError(e.message)); return () => timers.current.forEach(clearTimeout); }, []);

  const later = (fn, ms) => timers.current.push(setTimeout(fn, ms));
  const skip = () => { timers.current.forEach(clearTimeout); setOpening((o) => o && { ...o, phase: "done", shown: o.cards.length }); };

  const stage = (cards) => {
    timers.current.forEach(clearTimeout);
    timers.current = [];
    const seen = new Set(owned ?? []);
    const isNew = new Set();
    for (const c of cards) {
      const k = `${c.kind}:${c.card_id}`;
      if (!seen.has(k)) { isNew.add(c.id); seen.add(k); }
    }
    if (reduced()) { setOpening({ cards, phase: "done", shown: cards.length, isNew }); return; }
    setOpening({ cards, phase: "shake", shown: 0, isNew });
    let at = 300;
    later(() => setOpening((o) => ({ ...o, phase: "deal" })), at);
    cards.forEach((c, i) => {
      at += 250 + (c.rarity === "epic" || c.rarity === "legendary" ? 600 : 0);
      later(() => setOpening((o) => ({ ...o, shown: i + 1, phase: i + 1 === cards.length ? "done" : o.phase })), at);
    });
  };

  const open = async (source, n = 1, extra = {}) => {
    setError("");
    const all = [];
    try {
      for (let k = 0; k < n; k++) all.push(...(await api("shop/chest", { source, ...extra })));
    } catch (e) { setError(e.message); }
    if (all.length) stage(all);
    await refresh();
  };

  const buyThemed = async (theme) => {
    const th = me.prices.themed;
    const label = th.chests[theme] + (theme === "position" ? ` (posição ${themePos})` : "");
    const ok = await confirm({ title: "Comprar baú temático", confirmLabel: `Comprar por ${th.price} Pontos`,
      body: <p><b>{label}</b>: {th.cards} cartas do tema, com as chances normais de raridade, por <b>{th.price} Pontos</b>.
        Conta no limite diário de baús.</p> });
    if (!ok) return;
    await open("themed", 1, theme === "position" ? { theme, position: themePos } : { theme });
  };

  const buySingle = async (card) => {
    const def = cat[card.kind][card.card_id];
    const ok = await confirm({ title: "Comprar carta avulsa", confirmLabel: `Comprar por ${me.prices.single} Pontos`,
      body: <p>Uma cópia <b>Comum</b> de <b>{def.name}</b> ({KIND_LABEL[card.kind]}) por <b>{me.prices.single} Pontos</b>.</p> });
    if (!ok) return;
    try {
      const c = await api("shop/single", { kind: card.kind, card_id: card.card_id });
      notify(`Comprada: ${def.name}`);
      stage([c]);
      await refresh();
    } catch (e) { setError(e.message); }
  };

  // ao terminar, atualiza o que o jogador tem (o próximo baú compara com isto)
  useEffect(() => { if (opening?.phase === "done") loadOwned().catch(() => {}); }, [opening?.phase]);

  const summary = useMemo(() => {
    if (!opening) return null;
    const cs = opening.cards;
    const byR = RARITIES.slice().reverse().map((r) => [r, cs.filter((c) => c.rarity === r).length]).filter(([, n]) => n);
    const newItems = cs.filter((c) => c.kind === "item" && !found.has(c.card_id) && forgeable.has(c.card_id));
    return { n: cs.length, fresh: opening.isNew.size, byR, forge: new Set(newItems.map((c) => c.card_id)).size };
  }, [opening, found, forgeable]);

  const freeLeft = t.free_chests_cap - t.free_chests_claimed;
  const paidLeft = Math.min(t.chests_cap - t.chests_bought, Math.floor(me.points / me.prices.chest));
  const starter = me.starter ?? { left: 0, total: 0 };
  const th = me.prices.themed;
  const themedOk = th && me.points >= th.price && t.chests_bought < t.chests_cap;
  const singleOk = me.points >= me.prices.single && t.singles_bought < t.singles_cap;
  const pool = picker ? Object.values(cat[picker]).map((d) => ({ id: `cat:${picker}:${d.id}`, kind: picker, card_id: d.id, rarity: "common" })) : [];
  const busy = opening && opening.phase !== "done";

  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div className="row page-head"><h1 style={{ margin: 0 }}>Loja</h1><HelpLink ctx={ctx} place="loja" /></div>
        <span className="small muted">Gasta Pontos · você tem <Coin kind="points" value={me.points} /></span>
      </div>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}

      {starter.left > 0 && (
        <section className="panel grid starter-pack" data-guide="loja.starter">
          <h3>Pacote inicial · {starter.total - starter.left}/{starter.total} abertos</h3>
          <p className="small muted" style={{ margin: 0 }}>
            Seus primeiros {starter.total} baús são grátis e aleatórios. Eles trazem a base do time; o que faltar, o
            Guia mostra como completar com a Forja, a carta avulsa e os baús temáticos.
          </p>
          <ol className="starter-steps">
            {Array.from({ length: starter.total }, (_, i) => (
              <li key={i} className={i < starter.total - starter.left ? "done" : i + 1 === starter.next ? "next" : ""}>
                {i < starter.total - starter.left ? <span aria-hidden="true">✓</span> : <Glyph id="chest" size={14} />} Baú {i + 1}{i < starter.total - starter.left && <span className="sr-only"> (aberto)</span>}
              </li>
            ))}
          </ol>
          <div className="row">
            <button className="primary" data-guide="loja.starter-open" disabled={busy} onClick={() => open("starter")}>
              <Glyph id="chest" size={16} /> Abrir o baú {starter.next}
            </button>
            {starter.left > 1 && <button disabled={busy} onClick={() => open("starter", starter.left)}>{starter.left === starter.total ? `Abrir os ${starter.left}` : `Abrir os ${starter.left} restantes`}</button>}
          </div>
        </section>
      )}

      <div className="grid cols-2">
        <section className="panel grid" data-guide="loja.chests">
          <h3>Baús</h3>
          <p className="small muted" style={{ margin: 0 }}>
            {me.prices.chest_cards} cartas por baú. Chances por carta:{" "}
            {Object.entries(me.prices.chest_odds).map(([r, p]) => `${RARITY_LABEL[r]} ${Math.round(p * 100)}%`).join(" · ")}.
          </p>
          {me.pity?.enabled && (
            <p className="small" style={{ margin: 0 }} title="Conta as cartas dos baús (o pacote inicial não conta). A garantia nunca cai no meio de um baú.">
              <b>Sorte acumulada</b> · Épica ou melhor: {pityText(me.pity.epic)} · Lendária: {pityText(me.pity.legendary)}.
            </p>
          )}
          <div className="row">
            <DayCounter label="Grátis hoje" value={t.free_chests_claimed} cap={t.free_chests_cap} />
            <DayCounter label="Comprados" value={t.chests_bought} cap={t.chests_cap} hint={`Baús comprados hoje${vipCap(me, "chests")}`} />
          </div>
          <div className="row">
            <button className="primary" data-guide="loja.free-chest" disabled={freeLeft <= 0 || busy} onClick={() => open("free", freeLeft)}>
              <Glyph id="chest" size={16} /> Abrir {freeLeft > 1 ? `${freeLeft} baús grátis` : "baú grátis"}
            </button>
            <button disabled={paidLeft <= 0 || busy} onClick={() => open("paid")}>Comprar 1 baú · {me.prices.chest} Pontos</button>
            {paidLeft > 1 && <button disabled={busy} onClick={() => open("paid", paidLeft)}>Comprar {paidLeft} · {paidLeft * me.prices.chest} Pontos</button>}
          </div>
        </section>

        {th && (
          <section className="panel grid" data-guide="loja.themed">
            <h3>Baús temáticos</h3>
            <p className="small muted" style={{ margin: 0 }}>
              {th.cards} cartas de um tipo só, por {th.price} Pontos. Raridade com as chances normais. Contam no limite de baús do dia.
            </p>
            <div className="row">
              {Object.entries(th.chests).filter(([k]) => k !== "position").map(([k, l]) => (
                <button key={k} disabled={!themedOk || busy} onClick={() => buyThemed(k)}>{l}</button>
              ))}
            </div>
            <div className="row">
              <label className="small" htmlFor="theme-pos">Posição</label>
              <select id="theme-pos" value={themePos} onChange={(e) => setThemePos(Number(e.target.value))}>
                {POSITIONS.map((p) => <option key={p} value={p}>{p}</option>)}
              </select>
              <button disabled={!themedOk || busy} onClick={() => buyThemed("position")}>{th.chests.position}</button>
            </div>
          </section>
        )}

        <section className="panel grid">
          <h3>Carta avulsa</h3>
          <p className="small muted" style={{ margin: 0 }}>Uma cópia Comum da carta que você escolher, por {me.prices.single} Pontos.</p>
          <div className="row">
            <DayCounter label="Avulsas hoje" value={t.singles_bought} cap={t.singles_cap} hint={`Cartas avulsas hoje${vipCap(me, "singles")}`} />
          </div>
          <div className="row">
            {Object.entries(KIND_LABEL).map(([k, l]) => (
              <button key={k} disabled={!singleOk || busy} onClick={() => setPicker(k)}>Escolher {l.toLowerCase()}</button>
            ))}
          </div>
        </section>
      </div>

      {opening && (
        <section className={`panel grid opening ${opening.phase}`} aria-live="polite" data-guide="loja.opening">
          <div className="row" style={{ justifyContent: "space-between" }}>
            <h3 style={{ margin: 0 }}>{opening.phase === "done" ? `Você recebeu ${opening.cards.length} ${opening.cards.length === 1 ? "carta" : "cartas"}` : "Abrindo…"}</h3>
            {opening.phase !== "done" && <button onClick={skip}>Pular</button>}
          </div>
          {opening.phase === "shake" && (
            <div className={`chest-big ${best(opening.cards)}`}><Glyph id="chest" size={72} /></div>
          )}
          {opening.phase !== "shake" && (
            <div className="reveal">
              {opening.cards.map((c, i) => (i < opening.shown
                ? <div key={c.id} className={`flip shown burst ${c.rarity}`}><Card cat={cat} card={c} isNew={opening.isNew.has(c.id)} /></div>
                : <div key={c.id} className="card-back" aria-label="carta virada"><span>86</span></div>))}
            </div>
          )}
          {opening.phase === "done" && summary && (
            <p className="summary">
              <b>{summary.n}</b> {summary.n === 1 ? "carta" : "cartas"}
              {summary.fresh > 0 && <> · <span className="ok"><b>{summary.fresh}</b> {summary.fresh === 1 ? "nova" : "novas"} no álbum</span></>}
              {" · "}{summary.byR.map(([r, n]) => `${n} ${RARITY_LABEL[r]}`).join(", ")}
              {summary.forge > 0 && <> · <Glyph id="anvil" size={14} /> +{summary.forge} {summary.forge === 1 ? "item forjável" : "itens forjáveis"} na Oficina</>}
            </p>
          )}
        </section>
      )}

      <CardPicker open={!!picker} onClose={() => setPicker(null)} cat={cat} title={`Carta avulsa: ${KIND_LABEL[picker] ?? ""}`}
        cards={pool} onPick={buySingle}
        reason={(c) => (owned?.has(`${c.kind}:${c.card_id}`) ? "você já tem" : "nova para o álbum")} />
    </div>
  );
}
