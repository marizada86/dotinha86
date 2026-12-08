import { useEffect, useState } from "react";
import { RARITY_LABEL, api, cardInfo } from "./api.js";
import CardArt from "./CardArt.jsx";
import { PHASE_LABEL, fmt1 } from "./cardStats.js";
import { POS_NAME, USE_CARD_KEY } from "./deck.js";
import "./combat-view.css";

// Coleção no modo Combate (SPEC-DOTA86-039): só o que o jogador tem, por posição, na ordem que o motor calcula.
const GROUPS = [["hero", "Heróis"], ["pro", "Pro-players"], ["item", "Itens"]];
const PHASES = ["early", "mid", "late"];
const HELP = {
  hero: "Poder do herói na posição com o seu melhor pro-player dela, sem itens.",
  pro: "Poder do pro-player com o seu melhor herói para a posição, sem itens.",
  item: "Quanto o item soma ao seu melhor par da posição. Item completo só conta no late.",
};

// "Todos": uma linha por carta, na posição em que o total é maior (sem número vale menos que qualquer número).
function bestOfAll(positions) {
  const out = {};
  for (const [kind] of GROUPS) {
    const best = new Map();
    for (const n of [1, 2, 3, 4, 5]) {
      for (const row of positions[n][kind]) {
        const old = best.get(row.card.id);
        if (!old || (row.total ?? -Infinity) > (old.total ?? -Infinity)) best.set(row.card.id, { ...row, bestPos: n });
      }
    }
    out[kind] = [...best.values()].sort((a, b) => (b.total ?? -Infinity) - (a.total ?? -Infinity));
  }
  return out;
}

function Row({ cat, row, kind, onUse }) {
  const { card } = row;
  const { name } = cardInfo(cat, card);
  const plus = kind === "item" ? "+" : "";
  return (
    <li className="combat-row">
      <span className={`thumb rar-frame rar-${card.rarity}`}><CardArt cat={cat} card={card} width={56} height={40} /></span>
      <div className="combat-name">
        <b>{name}</b>
        <span className="small muted">
          {RARITY_LABEL[card.rarity]}{row.count > 1 ? ` ×${row.count}` : ""}
          {card.kind === "pro" ? ` · nv ${card.level}` : ""}
          {row.bestPos && row.total !== null ? ` · melhor na Pos ${row.bestPos}` : ""}
          {card.durability_max ? <span className={card.durability === 0 ? "bad" : ""}> · durabilidade {card.durability}/{card.durability_max}</span> : null}
        </span>
        {row.in_deck && <span className="tag">no deck</span>}
      </div>
      <dl className="combat-power">
        {PHASES.map((ph) => <div key={ph}><dt>{PHASE_LABEL[ph]}</dt><dd className={plus && row.power ? "ok" : undefined}>{row.power ? `${plus}${fmt1(row.power[ph])}` : "—"}</dd></div>)}
        <div className="total"><dt>Total</dt><dd>{row.total === null ? "—" : `${plus}${fmt1(row.total)}`}</dd></div>
      </dl>
      <button type="button" className="small" onClick={() => onUse(card, row.bestPos)} aria-label={`Usar ${name} no deck`}>Usar no deck</button>
    </li>
  );
}

export default function CombatView({ ctx }) {
  const { cat } = ctx;
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [pos, setPos] = useState("all");
  useEffect(() => { api("collection/combat").then(setData).catch((e) => setError(e.message)); }, []);
  if (error) return <div className="error" role="alert">{error}</div>;
  if (!data) return <p className="muted">Carregando…</p>;
  const here = pos === "all" ? bestOfAll(data.positions) : data.positions[pos];
  const use = (card, bestPos) => {
    sessionStorage.setItem(USE_CARD_KEY, JSON.stringify({ id: card.id, pos: pos === "all" ? bestPos ?? 1 : pos }));
    ctx.go("decks");
  };
  const nameOf = (kind, id) => cardInfo(cat, { kind, card_id: id }).name;
  return (
    <section className="grid" aria-label="Modo Combate">
      <div className="chips" role="group" aria-label="Posição">
        <button type="button" className={`chip ${pos === "all" ? "on" : ""}`} aria-pressed={pos === "all"} onClick={() => setPos("all")}>Todos</button>
        {[1, 2, 3, 4, 5].map((n) => (
          <button key={n} type="button" className={`chip ${pos === n ? "on" : ""}`} aria-pressed={pos === n} onClick={() => setPos(n)}>
            {n} · {POS_NAME[n]}
          </button>
        ))}
      </div>
      <p className="small muted" style={{ margin: 0 }}>
        {pos === "all" ? "Cada carta aparece uma vez, com o número da posição em que ela rende mais." : here.pair ? <>Melhor par seu aqui: <b>{nameOf("pro", here.pair.pro)}</b> com <b>{nameOf("hero", here.pair.hero)}</b>.</>
          : "Falta um pro-player ou um herói seu para esta posição: sem o par, não há número."}
      </p>
      {GROUPS.map(([kind, label]) => (
        <section key={kind} className="panel grid">
          <h2 className="combat-title">{label} <span className="small muted">{here[kind].length}</span></h2>
          <p className="small muted" style={{ margin: 0 }}>{HELP[kind]}</p>
          {here[kind].length === 0 ? <p className="muted" style={{ margin: 0 }}>Você não tem nenhum para esta posição.</p>
            : <ul className="combat-list">{here[kind].map((r) => <Row key={r.card.id} cat={cat} row={r} kind={kind} onUse={use} />)}</ul>}
        </section>
      ))}
      {data.teams.length > 0 && (
        <section className="panel grid">
          <h2 className="combat-title">Times <span className="small muted">{data.teams.length}</span></h2>
          <p className="small muted" style={{ margin: 0 }}>O bônus de time depende de quem está no deck: sem número aqui.</p>
          <ul className="combat-list">{data.teams.map((r) => <Row key={r.card.id} cat={cat} row={r} kind="team" onUse={use} />)}</ul>
        </section>
      )}
    </section>
  );
}
