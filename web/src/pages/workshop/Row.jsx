import { useId, useState } from "react";
import CardArt from "../../CardArt.jsx";
import { api, RARITY_LABEL } from "../../api.js";
import { Glyph } from "../../Icons.jsx";
import { deckLabel } from "./plan.js";

// A linha das quatro abas da Oficina (PLAN-DOTA86-031 §4.1): arte · nome · selo do deck · estado · uma ação
// principal · "Mais" (só quando há outra ação ou detalhe).
export function WorkRow({ cat, card, name, tag, state, action, more, guide }) {
  const [open, setOpen] = useState(false);
  const id = useId();
  return (
    <li className="wk-row">
      <span className={`thumb r-${card.rarity} ${card.durability === 0 ? "broken" : ""}`} aria-hidden="true">
        <CardArt cat={cat} card={card} width={72} height={48} />
      </span>
      <div className="wk-id">
        <b className="wk-name">{name}</b>
        <span className="wk-meta"><span className={`wk-rar r-${card.rarity}`}>{RARITY_LABEL[card.rarity]}</span>{tag}</span>
      </div>
      <div className="wk-state">{state}</div>
      <div className="wk-act">{action}</div>
      <div className="wk-extra">
        {more && (
          <button type="button" className="ghost" data-guide={guide} aria-expanded={open} aria-controls={open ? id : undefined}
            aria-label={`Mais: ${name}`} onClick={() => setOpen(!open)}>Mais</button>
        )}
      </div>
      {more && open && <div className="wk-more" id={id}>{more}</div>}
    </li>
  );
}

export function DeckTag({ place, prefix = "" }) {
  if (!place) return null;
  return (
    <span className="tag ok" title={`Deck ${place.deck}`}>
      {prefix}{deckLabel(place)}<span className="sr-only"> ({place.deck})</span>
    </span>
  );
}

export function FavoriteItemButton({ itemId, name, favorite, run, disabled = false }) {
  const label = favorite ? "Remover dos favoritos" : "Favoritar";
  return (
    <button type="button" className="ghost" aria-pressed={favorite} aria-label={`${label}: ${name}`}
      disabled={disabled} onClick={() => run(
        () => api("combat/favorite-item", { item_id: itemId, favorite: !favorite }),
        favorite ? `${name} removido dos favoritos.` : `${name} nos favoritos.`,
      )}>
      <span aria-hidden="true">{favorite ? "★" : "☆"}</span> {favorite ? "Favorita" : "Favoritar"}
    </button>
  );
}

/** "Dos seus decks" e "Resto da coleção" (recolhido). Sem nada de deck, é uma lista só. */
export function DeckSections({ mine, rest, render, restOpen = false }) {
  const list = (xs) => <ul className="wk-list">{xs.map(render)}</ul>;
  if (!mine.length) return list(rest);
  return (
    <>
      <div className="wk-group">
        <h2>Dos seus decks <span className="muted small">{mine.length}</span></h2>
        {list(mine)}
      </div>
      {rest.length > 0 && (
        <details className="wk-group" open={restOpen || undefined}>
          <summary>Resto da coleção <span className="muted small">{rest.length}</span></summary>
          {list(rest)}
        </details>
      )}
    </>
  );
}

/** Custo no botão: número e ícone à vista, a moeda por extenso para o leitor de tela. */
export function Frags({ value }) {
  return <span className="wk-cost">{value} <Glyph id="crystal" size={14} /><span className="sr-only"> Fragmentos</span></span>;
}
