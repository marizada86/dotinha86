import { useLayoutEffect, useRef } from "react";
import CardArt from "./CardArt.jsx";
import { Glyph } from "./Icons.jsx";
import { ITEM_QUEUES, moveDeckItem, queueCapacity } from "./deck.js";
import { SHOP_INFO } from "./shop.js";
import "./challenge.css";

const SHOPS = [
  { key: "starting", title: "Início", label: "Loja inicial", icon: "tower-1", add: "Item inicial" },
  { key: "mid_items", title: "Mid", label: "Loja do fim do Early", icon: "tower-2", add: "Item de mid game" },
  { key: "items", title: "Late", label: "Loja do Late", icon: "tower-3", add: "Item de late game" },
];
const format = (number) => Math.round(number).toLocaleString("pt-BR");

export function BuildThumbnail({ cat, card, width, height }) {
  return (
    <span className={`thumb challenge-art${card?.in_defense ? " guarding" : ""}`} aria-hidden="true" title={card?.in_defense ? "Na defesa: não luta" : undefined} style={{ width, height }}>
      <CardArt as="span" cat={cat} card={card} width={width} height={height} />
    </span>
  );
}

// `onShop` (Preparar desafio): a fila abre a loja da fase em vez do seletor simples (`onAdd`).
export default function DeckBuild({ cat, slot, byId, forecast, forecastSlot, updating, onAdd, onShop, onSlot, editor = false }) {
  const buildRef = useRef(null);
  const moved = useRef(null);
  const drag = useRef(null);
  useLayoutEffect(() => {
    if (!moved.current || updating) return;
    const row = buildRef.current?.querySelector(`[data-build-item="${moved.current}"]`);
    if (row && (document.activeElement === document.body || row.contains(document.activeElement))) {
      row.querySelector("button:not(:disabled)")?.focus();
    }
    moved.current = null;
  }, [slot, forecast, updating]);
  const entries = ITEM_QUEUES.flatMap((list) => slot[list].map((id, index) => {
    const card = byId[id];
    const item = cat.item[card?.card_id];
    const forecastIndex = forecastSlot?.[list]?.indexOf(id);
    const shop = forecast?.[list]?.[forecastIndex]?.loja;
    return { id, card, item, list, index, shop };
  }));
  const initialCost = entries.filter((entry) => entry.shop === "inicial").reduce((sum, entry) => sum + (entry.item?.cost ?? 0), 0);
  const reorder = (id, list, from, to) => {
    moved.current = id;
    onSlot({ [list]: moveDeckItem(slot[list], from, to) });
  };
  const renderItems = (items) => (
    <ul className="challenge-items">
      {items.map(({ id, card, item, list, index, shop }) => {
        const name = item?.name ?? "Carta indisponível";
        return (
          <li key={id} className="challenge-item" data-build-item={id} draggable={editor}
            onDragStart={editor ? (event) => {
              drag.current = { id, list, index };
              event.dataTransfer.effectAllowed = "move";
              event.dataTransfer.setData("text/plain", name);
            } : undefined}
            onDragOver={editor ? (event) => { if (drag.current?.list === list) event.preventDefault(); } : undefined}
            onDrop={editor ? (event) => {
              event.preventDefault();
              if (drag.current?.list === list && drag.current.index !== index) reorder(drag.current.id, list, drag.current.index, index);
              drag.current = null;
            } : undefined}
            onDragEnd={editor ? () => { drag.current = null; } : undefined}>
            {card && <BuildThumbnail cat={cat} card={card} width={38} height={34} />}
            <div className="challenge-item-name">
              <b>{name}</b>
              <span className="small muted">{item && `${format(item.cost)} ouro · `}Prioridade {index + 1}</span>
              {(shop === "quebrado" || card?.durability === 0) && <span className="small bad">Item quebrado</span>}
              {editor && card?.durability > 0 && card.durability < card.durability_max &&
                <span className="small warn">Desgaste · {card.durability}/{card.durability_max}</span>}
              {shop === "não chega" && <span className="small bad">Fora do orçamento previsto</span>}
              {list === "starting" && shop === "fim do early" && <span className="small muted">Compra prevista no Mid</span>}
            </div>
            <div className="challenge-item-actions">
              <button type="button" className="ghost" aria-label={`Subir ${name}`} disabled={index === 0}
                onClick={() => reorder(id, list, index, index - 1)}>↑</button>
              <button type="button" className="ghost" aria-label={`Descer ${name}`} disabled={index === slot[list].length - 1}
                onClick={() => reorder(id, list, index, index + 1)}>↓</button>
              <button type="button" className="ghost" aria-label={`Remover ${name}`}
                onClick={() => onSlot({ [list]: slot[list].filter((itemId) => itemId !== id) })}>×</button>
            </div>
          </li>
        );
      })}
    </ul>
  );
  return (
    <div className="grid" ref={buildRef} aria-busy={updating} data-guide={editor ? "decks.rail" : undefined}>
      {editor ? <details className="deck-build-help"><summary>Como as compras são previstas</summary>
        <p className="small muted">A ordem dos itens define a prioridade. A previsão usa o ouro médio da posição. Compras em partida podem variar.</p>
      </details> : <p className="small muted">A ordem dos itens define a prioridade de compra. A fase prevista depende do ouro acumulado.</p>}
      {updating && !editor && <p className="small muted">Atualizando previsão…</p>}
      <div className="challenge-build">
        {SHOPS.map(({ key, title, label, icon, add }) => {
          const items = entries.filter((entry) => entry.list === key);
          return (
            <section className="panel challenge-phase" key={key} aria-label={title}>
              <h3><Glyph id={icon} size={17} /> {title}</h3>
              <span className="small muted">{label}</span>
              {key === "starting" && <span className="small">{forecast && !updating
                ? `${format(initialCost)} ouro previsto · ${format(cat.rules.starting_gold - initialCost)} disponível`
                : `${format(cat.rules.starting_gold)} de ouro inicial`}</span>}
              {items.length ? renderItems(items) : <p className="small muted">Nenhum item na fila</p>}
              {slot[key].length < queueCapacity(slot, key, cat.rules.max_items ?? 6)
                ? (onShop
                  ? <button type="button" data-shop={key} onClick={() => onShop(key)}>{SHOP_INFO[key].open}</button>
                  : <button type="button" onClick={() => onAdd(key, add)}>+ {add}</button>)
                : <span className="small muted">{key === "items" ? "Limite de itens do Late" : "Limite compartilhado de Início e Mid"}</span>}
            </section>
          );
        })}
      </div>
    </div>
  );
}

