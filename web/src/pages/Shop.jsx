import { useEffect, useState } from "react";
import { KIND_LABEL, RARITY_LABEL, api, vipCap } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { CardPicker, Coin, DayCounter } from "../ui.jsx";
import HelpLink from "../guide/HelpLink.jsx";
import OpeningOverlay from "../OpeningOverlay.jsx";
import { OWN, ownSet, preloadOpening } from "../ownArt.js";

const pctOdd = (p) => `${(p * 100).toLocaleString("pt-BR", { maximumFractionDigits: 1 })}%`;

// Loja (Pontos): baús e carta avulsa (PLAN-DOTA86-008 §2.4, SPEC-DOTA86-009 fase 5).
// A abertura é uma sobreposição sobre o Altar (OpeningOverlay, PLAN-DOTA86-022 U2; bíblia §8): o baú abre, as cartas viram
// uma a uma; vários baús viram uma fila ("Próximo baú"). Pular sempre; movimento reduzido = direto.
// Pacote inicial (PLAN-DOTA86-013, D1): 5 baús comuns aleatórios; me.starter.next é o número do próximo (1–5).
const POSITIONS = [1, 2, 3, 4, 5];

// Sorte acumulada (PLAN-DOTA86-019 B-002): quantas cartas de baú faltam para a garantia, que vira a 1ª carta do próximo baú.
// U4 (PLAN-DOTA86-022): barra de progresso por garantia, com o texto ao lado (a barra sozinha não diz o número).
const pityText = (x) => (x.due ? "garantida na 1ª carta do próximo baú" : `faltam ${x.need - x.have} cartas`);
function PityBar({ label, x, tone }) {
  const pct = Math.min(100, Math.round((100 * x.have) / x.need));
  return (
    <div className={`pity-row ${x.due ? "due" : ""}`}>
      <span className="pity-label">{label}</span>
      <span className="pity-bar" role="progressbar" aria-label={`${label}: ${x.have} de ${x.need} cartas`} aria-valuemin={0} aria-valuemax={x.need} aria-valuenow={Math.min(x.have, x.need)}>
        <i style={{ width: `${pct}%`, background: `var(--${tone})` }} />
      </span>
      <span className="small pity-text">{x.have}/{x.need} · {pityText(x)}</span>
    </div>
  );
}

// Ilustração no canto do cartão (arte própria, PLAN-DOTA86-022 A3); decorativa, o texto continua sendo a informação.
const PanelArt = ({ name }) => <img className="own-img panel-art" style={{ "--own-size": "88px" }} {...ownSet(name)} alt="" aria-hidden="true" draggable={false} />;

export default function Shop({ ctx }) {
  const { me, cat, refresh, notify, confirm } = ctx;
  const t = me.today;
  const [owned, setOwned] = useState(null);       // Set "kind:card_id" antes da abertura (selo NOVA)
  const [found, setFound] = useState(new Set());  // itens que o jogador possui agora (cópia que não é da Forja)
  const [forgeable, setForgeable] = useState(new Set());
  const [opening, setOpening] = useState(null);   // { batches: [{ cards, chest }], isNew: Set, forge: n }
  const [picker, setPicker] = useState(null);     // kind
  const [error, setError] = useState("");
  const [themePos, setThemePos] = useState(1);

  const loadOwned = async () => {
    const [cs, forge] = await Promise.all([api("collection"), api("combat/forge")]);
    setOwned(new Set(cs.map((c) => `${c.kind}:${c.card_id}`)));
    setFound(new Set(forge.items.filter((i) => i.owned).map((i) => i.item_id)));     // posse atual: a Forja exige a carta
    setForgeable(new Set(forge.items.filter((i) => i.forgeable).map((i) => i.item_id)));
  };
  useEffect(() => { loadOwned().catch((e) => setError(e.message)); preloadOpening(); }, []);

  // `lists`: uma lista de cartas por baú, na ordem em que saíram. O que é NOVO e o que dá para forjar é calculado AGORA, com
  // o que o jogador tinha antes (depois da abertura a coleção já inclui as cartas).
  const stage = (lists, chest = true) => {
    const seen = new Set(owned ?? []);
    const isNew = new Set();
    for (const c of lists.flat()) {
      const k = `${c.kind}:${c.card_id}`;
      if (!seen.has(k)) { isNew.add(c.id); seen.add(k); }
    }
    const newItems = lists.flat().filter((c) => c.kind === "item" && !found.has(c.card_id) && forgeable.has(c.card_id));
    setOpening({ batches: lists.map((cards) => ({ cards, chest })), isNew, forge: new Set(newItems.map((c) => c.card_id)).size });
  };

  const open = async (source, n = 1, extra = {}) => {
    setError("");
    const lists = [];
    try {
      for (let k = 0; k < n; k++) lists.push(await api("shop/chest", { source, ...extra }));
    } catch (e) { setError(e.message); }
    if (lists.length) stage(lists);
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
    const ok = await confirm({ title: "Comprar pacote avulso", confirmLabel: `Comprar por ${me.prices.single} Pontos`,
      body: <p>Uma cópia <b>Comum</b> de <b>{def.name}</b> ({KIND_LABEL[card.kind]}) por <b>{me.prices.single} Pontos</b>.</p> });
    if (!ok) return;
    try {
      const c = await api("shop/single", { kind: card.kind, card_id: card.card_id });
      stage([[c]], false);          // sem aviso: ele entregaria a carta antes de o pacote rasgar
      await refresh();
    } catch (e) { setError(e.message); }
  };

  const freeLeft = t.free_chests_cap - t.free_chests_claimed;
  const paidLeft = Math.min(t.chests_cap - t.chests_bought, Math.floor(me.points / me.prices.chest));
  const starter = me.starter ?? { left: 0, total: 0 };
  const th = me.prices.themed;
  const themedOk = th && me.points >= th.price && t.chests_bought < t.chests_cap;
  const singleOk = me.points >= me.prices.single && t.singles_bought < t.singles_cap;
  const pool = picker ? Object.values(cat[picker]).map((d) => ({ id: `cat:${picker}:${d.id}`, kind: picker, card_id: d.id, rarity: "common" })) : [];
  const busy = !!opening;

  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div className="row page-head"><h1 style={{ margin: 0 }}>Loja</h1><HelpLink ctx={ctx} place="loja" /></div>
        <span className="small muted">Gasta Pontos · você tem <Coin kind="points" value={me.points} /></span>
      </div>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}

      {starter.left > 0 && (
        <section className="panel grid starter-pack" data-guide="loja.starter">
          <div className="row panel-head"><h3>Pacote inicial · {starter.total - starter.left}/{starter.total} abertos</h3><PanelArt name={OWN.chest.closed} /></div>
          <p className="small muted" style={{ margin: 0 }}>
            Seus primeiros {starter.total} baús são grátis e aleatórios. Eles trazem a base do time; o que faltar, o
            Guia mostra como completar com a Forja, o pacote avulso e os baús temáticos.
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
          <div className="row panel-head"><h3>Baús</h3><PanelArt name={OWN.chest.closed} /></div>
          <p className="small muted" style={{ margin: 0 }}>
            {me.prices.chest_cards} cartas por baú. Chances por carta, pro-players, heróis e times:{" "}
            {Object.entries(me.prices.chest_odds).map(([r, p]) => `${RARITY_LABEL[r]} ${pctOdd(p)}`).join(" · ")}. Itens:{" "}
            {Object.entries(me.prices.item_odds).map(([r, p]) => `${RARITY_LABEL[r]} ${pctOdd(p)}`).join(" · ")}.
          </p>
          {me.pity?.enabled && (
            <div className="pity grid" style={{ gap: 4 }} title="Conta as cartas dos baús (o pacote inicial não conta). A garantia nunca cai no meio de um baú.">
              <b className="small">Sorte acumulada</b>
              <PityBar label="Épica ou melhor" x={me.pity.epic} tone="epica" />
              <PityBar label="Lendária" x={me.pity.legendary} tone="lendaria" />
            </div>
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
            <div className="row panel-head"><h3>Baús temáticos</h3><PanelArt name={OWN.chest.closed} /></div>
            <p className="small muted" style={{ margin: 0 }}>
              {th.cards} cartas de um tipo só, por {th.price} Pontos. Raridade com as chances normais. Contam no limite de baús do dia.
            </p>
            <div className="row">
              {Object.entries(th.chests).filter(([k]) => k !== "position").map(([k, l]) => (
                <button key={k} disabled={!themedOk || busy} onClick={() => buyThemed(k)}>{l} · {th.price} Pontos</button>
              ))}
            </div>
            <div className="row">
              <label className="small" htmlFor="theme-pos">Posição</label>
              <select id="theme-pos" value={themePos} onChange={(e) => setThemePos(Number(e.target.value))}>
                {POSITIONS.map((p) => <option key={p} value={p}>{p}</option>)}
              </select>
              <button disabled={!themedOk || busy} onClick={() => buyThemed("position")}>{th.chests.position} · {th.price} Pontos</button>
            </div>
          </section>
        )}

        <section className="panel grid">
          <div className="row panel-head"><h3>Pacote avulso</h3><PanelArt name={OWN.pack.case} /></div>
          <p className="small muted" style={{ margin: 0 }}>Um pacote de figurinhas com 1 carta: a cópia Comum que você escolher, por {me.prices.single} Pontos. Pro-player que é
            adversário no Modo Carreira só depois de você vencê-lo. O limite renova de 8 em 8 horas (00h, 08h e 16h de Brasília).</p>
          <div className="row">
            <DayCounter label="Avulsos" value={t.singles_bought} cap={t.singles_cap} hint={`Pacotes avulsos nesta janela de 8 h${vipCap(me, "singles")}`} />
            <span className="small muted">Renova às {new Date(t.singles_resets_at).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}</span>
          </div>
          <div className="row">
            {Object.entries(KIND_LABEL).map(([k, l]) => (
              <button key={k} disabled={!singleOk || busy} onClick={() => setPicker(k)}>Escolher {l.toLowerCase()}</button>
            ))}
          </div>
        </section>
      </div>

      {opening && (
        <OpeningOverlay cat={cat} batches={opening.batches} isNew={opening.isNew} forgeCount={opening.forge}
          onSettled={() => loadOwned().catch(() => {})}
          onClose={(pending) => { setOpening(null); if (pending === true) notify("As cartas já estão na sua Coleção"); }} />
      )}

      <CardPicker open={!!picker} onClose={() => setPicker(null)} cat={cat} title={`Pacote avulso: ${KIND_LABEL[picker] ?? ""}`}
        cards={pool} onPick={buySingle}
        blocked={(c) => (c.kind === "pro" && me.single_locks?.[c.card_id] ? `vença a etapa ${me.single_locks[c.card_id]} do Modo Carreira` : null)}
        reason={(c) => (owned?.has(`${c.kind}:${c.card_id}`) ? "você já tem" : "nova para o álbum")} />
    </div>
  );
}
