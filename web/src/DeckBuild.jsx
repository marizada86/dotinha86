import { useLayoutEffect, useRef, useState } from "react";
import { RARITY_LABEL } from "./api.js";
import { slotRows } from "./buildRules.js";
import CardArt from "./CardArt.jsx";
import { Glyph } from "./Icons.jsx";
import { ITEM_QUEUES, moveDeckItem, queueCapacity } from "./deck.js";
import SequenceButton from "./SequenceDialog.jsx";
import { SHOP_INFO } from "./shop.js";
import "./challenge.css";

const SHOPS = [
  { key: "starting", title: "Início", label: "Loja inicial", icon: "tower-1", add: "Item inicial" },
  { key: "mid_items", title: "Mid", label: "Loja do fim do Early", icon: "tower-2", add: "Item de mid game" },
  { key: "items", title: "Late", label: "Loja do Late", icon: "tower-3", add: "Item de late game" },
];
// combate novo: a compra é na hora e cada lista abre na sua fase
const OPENS = { starting: "Compra desde a saída", mid_items: "Abre aos 12 min", items: "Abre aos 25 min" };
const format = (number) => Math.round(number).toLocaleString("pt-BR");

export const rarityFrame = (rarity) => (rarity ? ` rar-frame rar-${rarity}` : "");

export function BuildThumbnail({ cat, card, width, height }) {
  return (
    <span className={`thumb challenge-art${card?.in_defense ? " guarding" : ""}${rarityFrame(card?.rarity)}`} aria-hidden="true"
      title={[card?.rarity && RARITY_LABEL[card.rarity], card?.in_defense && "Na defesa: não luta"].filter(Boolean).join(" · ") || undefined} style={{ width, height }}>
      <CardArt as="span" cat={cat} card={card} width={width} height={height} />
    </span>
  );
}

// `onShop` (Preparar desafio): a fila abre a loja da fase em vez do seletor simples (`onAdd`).
export default function DeckBuild({ cat, slot, byId, forecast, forecastSlot, updating, onAdd, onShop, onSlot, actions, sequence, editor = false }) {
  const buildRef = useRef(null);
  const moved = useRef(null);
  const drag = useRef(null);
  const [picked, setPicked] = useState(null);                 // ícone aberto no editor de Decks
  useLayoutEffect(() => {
    if (!moved.current || updating) return;
    const row = buildRef.current?.querySelector(`[data-build-item="${moved.current}"]`);
    if (row && (document.activeElement === document.body || row.contains(document.activeElement))) {
      row.querySelector("button:not(:disabled)")?.focus();
    }
    moved.current = null;
  }, [slot, forecast, updating]);
  const rules = Object.fromEntries(slotRows(cat, slot, byId).map((row) => [row.id, row]));
  const priceText = (id, item) => {
    const paid = rules[id]?.price;
    return paid != null && paid < item.cost ? `${format(paid)} ouro (evolução)` : `${format(item.cost)} ouro`;
  };
  const entries = ITEM_QUEUES.flatMap((list) => slot[list].map((id, index) => {
    const card = byId[id];
    const item = cat.item[card?.card_id];
    const forecastIndex = forecastSlot?.[list]?.indexOf(id);
    const shop = forecast?.[list]?.[forecastIndex]?.loja;
    return { id, card, item, list, index, shop, problem: rules[id]?.problem };
  }));
  const initialCost = entries.filter((entry) => entry.shop === "inicial").reduce((sum, entry) => sum + (rules[entry.id]?.price ?? entry.item?.cost ?? 0), 0);
  const reorder = (id, list, from, to) => {
    moved.current = id;
    onSlot({ [list]: moveDeckItem(slot[list], from, to) });
  };
  const renderItems = (items) => (
    <ul className="challenge-items">
      {items.map(({ id, card, item, list, index, shop, problem }) => {
        const name = item?.name ?? "Carta indisponível";
        return (
          <li key={id} className="challenge-item" data-build-item={id}>
            {card && <BuildThumbnail cat={cat} card={card} width={38} height={34} />}
            <div className="challenge-item-name">
              <b>{name}</b>
              <span className="small muted">{item && `${priceText(id, item)} · `}Prioridade {index + 1}</span>
              {problem && <span className="small bad">Fora da regra: {problem}. Não entra na partida.</span>}
              {(shop === "quebrado" || card?.durability === 0) && <span className="small bad">Item quebrado</span>}
              {shop === "não chega" && <span className="small bad">Fora do orçamento previsto</span>}
              {shop === "sem espaço" && <span className="small bad">Sem espaço: marque uma venda na sequência</span>}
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
  const warningsOf = ({ card, list, shop, problem }) => [
    problem && ["bad", `Fora da regra: ${problem}`],
    (shop === "quebrado" || card?.durability === 0) && ["bad", "Item quebrado"],
    card?.durability > 0 && card.durability < card.durability_max && ["warn", `Desgaste · ${card.durability}/${card.durability_max}`],
    shop === "não chega" && ["bad", "Fora do orçamento previsto"],
    shop === "sem espaço" && ["bad", "Sem espaço: marque uma venda na sequência"],
    list === "starting" && shop === "fim do early" && ["muted", "Compra prevista no Mid"],
    card?.in_defense && ["warn", "Na defesa: não luta"],
  ].filter(Boolean);
  // Decks: mochila como no Dota (3 em cima, 3 embaixo, vazios à vista), só com os ícones, na ordem de compra. A borda marca o aviso; clicar abre nome, preço, avisos e as ações.
  const renderIcons = (items) => {
    const open = items.find((entry) => entry.id === picked);
    const openName = open?.item?.name ?? "Carta indisponível";
    return (
      <>
        <ul className="build-icons">
          {items.map((entry) => {
            const { id, card, item, list, index } = entry;
            const warnings = warningsOf(entry);
            const tone = ["bad", "warn", "muted"].find((t) => warnings.some(([kind]) => kind === t)) ?? "";
            const label = [item?.name ?? "Carta indisponível", item && priceText(id, item), `Prioridade ${index + 1}`,
              ...warnings.map(([, text]) => text)].filter(Boolean).join(" · ");
            return (
              <li key={id} data-build-item={id} draggable
                onDragStart={(event) => {
                  drag.current = { id, list, index };
                  event.dataTransfer.effectAllowed = "move";
                  event.dataTransfer.setData("text/plain", label);
                }}
                onDragOver={(event) => { if (drag.current?.list === list) event.preventDefault(); }}
                onDrop={(event) => {
                  event.preventDefault();
                  if (drag.current?.list === list && drag.current.index !== index) reorder(drag.current.id, list, drag.current.index, index);
                  drag.current = null;
                }}
                onDragEnd={() => { drag.current = null; }}>
                <button type="button" className={`build-icon ${tone}`} title={label} aria-label={label} aria-pressed={picked === id}
                  onClick={() => setPicked(picked === id ? null : id)}>
                  {card ? <BuildThumbnail cat={cat} card={card} width={44} height={32} /> : "?"}
                  <i aria-hidden="true">{index + 1}</i>
                </button>
              </li>
            );
          })}
          {Array.from({ length: Math.max(0, 6 - items.length) }, (_, i) => <li key={`empty-${i}`} className="build-slot-empty" aria-hidden="true" />)}
        </ul>
        {open && (
          <div className="build-picked">
            <span><b>{openName}</b>{open.item && <span className="muted"> · {priceText(open.id, open.item)}</span>}</span>
            {warningsOf(open).map(([tone, text]) => <span key={text} className={`small ${tone}`}>{text}</span>)}
            <div className="build-picked-actions">
              <button type="button" aria-label={`Subir ${openName}`} disabled={open.index === 0}
                onClick={() => reorder(open.id, open.list, open.index, open.index - 1)}>←</button>
              <button type="button" aria-label={`Descer ${openName}`} disabled={open.index === slot[open.list].length - 1}
                onClick={() => reorder(open.id, open.list, open.index, open.index + 1)}>→</button>
              <button type="button" aria-label={`Remover ${openName}`}
                onClick={() => { setPicked(null); onSlot({ [open.list]: slot[open.list].filter((itemId) => itemId !== open.id) }); }}>×</button>
            </div>
          </div>
        )}
      </>
    );
  };
  const limitOf = (key) => (key === "items" ? "Limite de itens do Late" : "Limite compartilhado de Início e Mid");
  // a linha de cada fila: no editor as três têm uma, para as mochilas ficarem na mesma altura
  const lineOf = (key) => {
    if (key === "starting") {
      return forecast && !updating ? `${format(initialCost)} ouro previsto · ${format(cat.rules.starting_gold - initialCost)} disponível`
        : `${format(cat.rules.starting_gold)} de ouro inicial`;
    }
    return editor && slot[key].length >= queueCapacity(slot, key, cat.rules.max_items ?? 6) ? limitOf(key) : "";
  };
  return (
    <div className="grid" ref={buildRef} aria-busy={updating} data-guide={editor ? "decks.rail" : undefined}>
      {!editor && (
        <div className="row challenge-build-note">
          <p className="small muted">A ordem dos itens define a prioridade de compra. A fase prevista depende do ouro acumulado.</p>
          {actions}
        </div>
      )}
      {updating && !editor && <p className="small muted">Atualizando previsão…</p>}
      <SequenceButton cat={cat} slot={slot} byId={byId} sequence={sequence} updating={updating} onSlot={onSlot}
        who={cat.hero?.[byId[slot.hero]?.card_id]?.name} />
      <div className="challenge-build">
        {SHOPS.map(({ key, title, label, icon, add }) => {
          const items = entries.filter((entry) => entry.list === key);
          return (
            <section className="panel challenge-phase" key={key} aria-label={title}>
              <h3><Glyph id={icon} size={17} /> {title}</h3>
              <span className="small muted">{cat.rules.builds ? OPENS[key] : label}</span>
              {editor ? <span className="small build-line" title={lineOf(key)}>{lineOf(key) || " "}</span>
                : key === "starting" && <span className="small">{lineOf(key)}</span>}
              {editor ? renderIcons(items) : items.length ? renderItems(items) : <p className="small muted">Nenhum item na fila</p>}
              {editor || slot[key].length < queueCapacity(slot, key, cat.rules.max_items ?? 6)
                ? (onShop
                  ? <button type="button" data-shop={key} onClick={() => onShop(key)}>{SHOP_INFO[key].open}</button>
                  : <button type="button" onClick={() => onAdd(key, add)}>+ {add}</button>)
                : <span className="small muted">{limitOf(key)}</span>}
            </section>
          );
        })}
      </div>
    </div>
  );
}

