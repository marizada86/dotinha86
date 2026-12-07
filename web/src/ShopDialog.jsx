import { useEffect, useId, useMemo, useRef, useState } from "react";
import { BuildThumbnail } from "./DeckBuild.jsx";
import { Glyph } from "./Icons.jsx";
import { SHOP_INFO, SHOP_ORDER, copiesText, filterStock, shopStock } from "./shop.js";
import { EmptyState, Tabs, closeOnBackdrop } from "./ui.jsx";
import "./challenge.css";

const format = (number) => Math.round(number).toLocaleString("pt-BR");

/**
 * Loja de itens da preparação (B-018). Abre na fila do botão que a chamou, lembra o herói da posição e deixa trocar de
 * fase sem fechar. Escolher um item o põe no fim da fila e fecha; fechar sem escolher não muda nada.
 * `shop`: { queue, position } ou null (fechada). `cards` é a coleção carregada.
 */
export default function ShopDialog({ shop, cat, cards, deck, heroName, positionName, onClose, onSwitch, onPick }) {
  const ref = useRef(null);
  const sid = useId();
  const [text, setText] = useState("");
  const [category, setCategory] = useState(null);
  const open = Boolean(shop);
  const queue = shop?.queue ?? "starting";
  const heroCard = useMemo(() => {
    const id = deck.slots.find((slot) => slot.position === shop?.position)?.hero;
    return cards.find((card) => card.id === id) ?? null;
  }, [cards, deck, shop?.position]);
  const stock = useMemo(() => (open ? shopStock(cat, cards, deck, { position: shop.position, queue, heroCard }) : null),
    [open, cat, cards, deck, shop?.position, queue, heroCard]);
  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (open && !dialog.open) {
      setText("");
      setCategory(null);
      dialog.showModal();
    }
    if (!open && dialog.open) dialog.close();
  }, [open]);
  useEffect(() => { setCategory(null); }, [queue]);

  const info = SHOP_INFO[queue];
  const shown = stock ? filterStock(stock.entries, text, category) : [];
  const sections = stock ? (category ? stock.categories.filter(({ key }) => key === category) : stock.categories)
    .map(({ key, label }) => ({ key, label, items: shown.filter((entry) => entry.category === key) }))
    .filter((section) => section.items.length) : [];
  const phaseTabs = SHOP_ORDER.map((id) => ({ id, label: id === "items" ? `${SHOP_INFO[id].phase} · Secreta` : SHOP_INFO[id].phase }));

  return (
    <dialog ref={ref} className="drawer shop-dialog" aria-labelledby={`${sid}-t`} onCancel={(event) => { event.preventDefault(); onClose(); }}
      onClick={closeOnBackdrop(onClose)}>
      {stock && <>
        <header className="drawer-head">
          <div>
            <h2 id={`${sid}-t`}>{info.title}</h2>
            <span className="small muted">{positionName} · {heroName ?? "sem herói"} · fila {info.phase}</span>
          </div>
          <button type="button" className="ghost icon" onClick={onClose} aria-label="Fechar a loja e voltar ao herói"><Glyph id="close" size={18} /></button>
        </header>
        <Tabs tabs={phaseTabs} value={queue} onChange={(id) => onSwitch(id)} label="Fase da loja" />
        <input type="search" placeholder="buscar pelo nome" value={text} onChange={(event) => setText(event.target.value)} aria-label="Buscar item" />
        {stock.categories.length > 1 && <div className="chips" role="group" aria-label="Categoria do item">
          <button type="button" className={`chip ${!category ? "on" : ""}`} aria-pressed={!category} onClick={() => setCategory(null)}>Todas</button>
          {stock.categories.map(({ key, label }) => (
            <button key={key} type="button" className={`chip ${category === key ? "on" : ""}`} aria-pressed={category === key}
              onClick={() => setCategory(key)}>{label}</button>
          ))}
        </div>}
        <p className="small muted shop-status" role="status">
          Fila {info.phase}: {stock.used} de {stock.capacity}
          {queue !== "items" && " (Início e Mid dividem o limite)"}
          {stock.goldLeft != null && ` · ${format(Math.max(0, stock.goldLeft))} de ouro inicial livre`}
          {stock.full && " · fila cheia: tire um item antes de comprar outro"}
        </p>
        <div className="shop-body">
          {stock.entries.length === 0 && <EmptyState icon="chest" text="Você não tem itens que esta loja venda." />}
          {stock.entries.length > 0 && shown.length === 0 && <EmptyState icon="chest" text="Nenhum item com esse filtro." />}
          {sections.map((section) => (
            <section key={section.key} aria-label={section.label} className="shop-section">
              <h3>{section.label} <span className="small muted">{section.items.length}</span></h3>
              <ul className="shop-grid">
                {section.items.map((entry) => {
                  const blocked = !entry.available || stock.full;
                  return (
                    <li key={entry.id}>
                      <button type="button" className="shop-tile" disabled={blocked} data-item={entry.id}
                        onClick={() => onPick(entry.card, queue)}>
                        <BuildThumbnail cat={cat} card={entry.card ?? { kind: "item", card_id: entry.id }} width={56} height={44} />
                        <span className="shop-tile-text">
                          <b>{entry.name}</b>
                          <span className="small">{format(entry.cost)} ouro</span>
                          <span className="small muted">{entry.available ? copiesText(entry) : "0 cópias livres"}</span>
                          {entry.reason && <span className="small bad">{entry.reason}</span>}
                          {entry.available && entry.tags.map((tag) => <span key={tag.text} className={`small ${tag.tone}`}>{tag.text}</span>)}
                        </span>
                      </button>
                    </li>
                  );
                })}
              </ul>
            </section>
          ))}
        </div>
      </>}
    </dialog>
  );
}
