import { useState } from "react";
import Card from "./Card.jsx";
import { PHASES, PHASE_LABEL } from "./cardStats.js";
import { POS_NAME, SYNERGY_TAG } from "./deck.js";
import { Glyph, PosGlyph } from "./Icons.jsx";

// Lanes do editor de deck (SPEC-DOTA86-009 fase 2), compartilhadas entre Decks (coleção) e o sandbox do
// playtester (catálogo inteiro, SPEC-DOTA86-012 PT3a). `byId` resolve o id de carta do rascunho na carta mostrada;
// `tools(id)` (opcional) desenha controles extras sob cada carta e item (raridade e nível, no sandbox).
const TOWER = { early: "tower-1", mid: "tower-2", late: "tower-3" };
const MILESTONES = [
  ["inicial", "Loja inicial", "tower-1"],
  ["fim do early", "Fim do early", "tower-2"],
  ["late", "Loja do late", "tower-3"],
];

export default function Lane({ cat, slot, byId, build, lane, setPicker, setSlot, moveItem, tools }) {
  const pos = slot.position;
  const title = `Pos ${pos} · ${POS_NAME[pos]}`;
  return (
    <section className="lane" aria-label={title}>
      <header className="lane-head"><PosGlyph pos={pos} size={18} /> <b>Pos {pos}</b> <span className="muted">{POS_NAME[pos]}</span></header>

      <CardSlot cat={cat} card={byId[slot.pro]} label="Escolher pro-player" tools={tools}
        onPick={() => setPicker({ kind: "pro", position: pos, keep: slot.pro, title: `Pro-player para a ${title}` })} />
      <CardSlot cat={cat} card={byId[slot.hero]} label="Escolher herói" tools={tools}
        onPick={() => setPicker({ kind: "hero", position: pos, keep: slot.hero, title: `Herói para a ${title}` })} />

      {lane && (
        <div className="lane-power">
          <span className={`tag ${SYNERGY_TAG(lane.sinergia)}`}>{lane.sinergia}</span>
          <div className="mini-trio" aria-label="Poder da lane por fase">
            {PHASES.map((ph) => (
              <span key={ph} title={`${PHASE_LABEL[ph]}: poder da lane com a build completa`}>
                <Glyph id={TOWER[ph]} size={11} /> <b>{Math.round(lane.poder[ph])}</b>
              </span>
            ))}
          </div>
        </div>
      )}

      <Timeline cat={cat} slot={slot} byId={byId} build={build} />

      <ItemList cat={cat} slot={slot} byId={byId} lst="starting" tier="initial" build={build}
        setPicker={setPicker} setSlot={setSlot} moveItem={moveItem} tools={tools} />
      <ItemList cat={cat} slot={slot} byId={byId} lst="items" tier="complete" build={build}
        setPicker={setPicker} setSlot={setSlot} moveItem={moveItem} tools={tools} />
    </section>
  );
}

function CardSlot({ cat, card, label, onPick, tools }) {
  if (!card) return <button type="button" className="slot-empty" onClick={onPick}>+ {label}</button>;
  const extra = tools?.(card.id);
  const c = <Card size="s" cat={cat} card={card} onClick={onPick} />;
  return extra ? <div className="slot-card">{c}{extra}</div> : c;
}

// Linha do tempo de build (bíblia §7): três marcos de loja; cada item no marco em que chega; "não chega" no fim.
function Timeline({ cat, slot, byId, build }) {
  if (!build) return <p className="small muted" style={{ margin: 0 }}>Escolha o herói para ver quando cada item chega.</p>;
  // a prévia chega 250 ms depois da edição: posições que já saíram do rascunho ficam de fora
  const all = [...build.starting.map((x, i) => ({ ...x, id: slot.starting[i] })), ...build.items.map((x, i) => ({ ...x, id: slot.items[i] }))]
    .filter((x) => x.id != null);
  const at = (loja) => all.filter((x) => x.loja === loja);
  const late = [...at("não chega"), ...at("quebrado")];
  const name = (x) => cat.item[byId[x.id]?.card_id]?.name ?? x.item;
  return (
    <ol className="rail" aria-label="Linha do tempo de build" data-guide="decks.rail">
      {MILESTONES.map(([key, label, icon]) => (
        <li key={key}>
          <span className="mark"><Glyph id={icon} size={12} /> {label}</span>
          <span className="chips">
            {at(key).length ? at(key).map((x) => <span key={x.id} className="chip-item">{name(x)}</span>)
              : <span className="small muted">—</span>}
          </span>
        </li>
      ))}
      {late.length > 0 && (
        <li className="miss">
          <span className="mark"><Glyph id="alert" size={12} /> Não chega</span>
          <span className="chips">
            {late.map((x) => <span key={x.id} className="chip-item bad">{name(x)}{x.loja === "quebrado" ? " (quebrado)" : ""}</span>)}
          </span>
        </li>
      )}
    </ol>
  );
}

// Lista de itens na ordem de compra: arrastar para reordenar, ↑ ↓ pelo teclado, × tira.
function ItemList({ cat, slot, byId, lst, tier, build, setPicker, setSlot, moveItem, tools }) {
  const pos = slot.position;
  const [drag, setDrag] = useState(null);
  const label = tier === "initial" ? "Itens iniciais" : "Itens completos";
  return (
    <div className="items">
      <span className="items-title">{label} <span className="muted">{slot[lst].length}/6</span></span>
      <ol className="ilist">
        {slot[lst].map((id, i) => {
          const c = byId[id];
          const def = c && cat.item[c.card_id];
          const fc = build?.[lst]?.[i];
          return (
            <li key={id} draggable className={drag === i ? "dragging" : ""}
              onDragStart={(e) => { setDrag(i); e.dataTransfer.effectAllowed = "move"; }}
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => { e.preventDefault(); if (drag !== null) moveItem(pos, lst, drag, i); setDrag(null); }}
              onDragEnd={() => setDrag(null)}>
              <span className="grip" aria-hidden="true">⋮⋮</span>
              <span className="grow" title={def ? `${def.name} · ${def.cost} de ouro` : ""}>{i + 1}. {def?.name ?? "?"}</span>
              {tools?.(id, "item")}
              {fc?.loja === "quebrado" && <Glyph id="gear-broken" size={14} label="quebrado: não entra" className="bad" />}
              {fc?.loja === "não chega" && <Glyph id="alert" size={14} label="não chega: falta ouro" className="bad" />}
              <button type="button" className="ghost" disabled={i === 0} aria-label={`Subir ${def?.name}`} onClick={() => moveItem(pos, lst, i, i - 1)}>↑</button>
              <button type="button" className="ghost" disabled={i === slot[lst].length - 1} aria-label={`Descer ${def?.name}`} onClick={() => moveItem(pos, lst, i, i + 1)}>↓</button>
              <button type="button" className="ghost" aria-label={`Tirar ${def?.name}`} onClick={() => setSlot(pos, { [lst]: slot[lst].filter((x) => x !== id) })}>×</button>
            </li>
          );
        })}
      </ol>
      {slot[lst].length < 6 && (
        <button type="button" className="ghost small add" onClick={() => setPicker({ kind: "item", position: pos, tier, title: `${label} · Pos ${pos}` })}>
          + {tier === "initial" ? "item inicial" : "item completo"}
        </button>
      )}
    </div>
  );
}
