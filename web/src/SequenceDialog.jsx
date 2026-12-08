// Botão "Sequência de compra/venda" de um herói (SPEC-DOTA86-075-D S9): todos os passos em ordem, por fase, com preço,
// ouro recuperado e a mochila depois de cada um. Reordenar mexe na própria lista; a venda fica em `slot.sales`.
import { useEffect, useRef, useState } from "react";
import { moveDeckItem } from "./deck.js";
import { Glyph } from "./Icons.jsx";
import { addSale, lacksRoom, removeSale, sellable, sellValue } from "./sales.js";
import "./sequence.css";

const PHASES = [["starting", "Início · compra desde a saída"], ["mid_items", "Mid · abre aos 12 min"], ["items", "Late · abre aos 25 min"]];
const format = (number) => Math.round(number).toLocaleString("pt-BR");

export default function SequenceButton({ cat, slot, byId, sequence, updating, onSlot, who }) {
  const [open, setOpen] = useState(false);
  if (!cat.rules?.builds || !slot.hero) return null;
  const count = slot.sales?.length ?? 0;
  return (
    <>
      <button type="button" className="seq-open" data-sequence onClick={() => setOpen(true)} disabled={!sequence?.steps.length}
        title={sequence?.steps.length ? undefined : "Escolha itens para montar a sequência"}>
        Sequência de compra/venda{count > 0 && ` · ${count} ${count === 1 ? "venda" : "vendas"}`}
        {lacksRoom(sequence) && <span className="bad"> <Glyph id="alert" size={14} /> falta espaço</span>}
      </button>
      {open && sequence && <SequenceDialog cat={cat} slot={slot} byId={byId} sequence={sequence} updating={updating}
        onSlot={onSlot} who={who} onClose={() => setOpen(false)} />}
    </>
  );
}

function SequenceDialog({ cat, slot, byId, sequence, updating, onSlot, who, onClose }) {
  const ref = useRef(null);
  useEffect(() => { ref.current?.showModal(); }, []);
  const { steps } = sequence;
  const name = (id) => cat.item[id]?.name ?? id;
  const sales = slot.sales ?? [];
  // a prévia chega depois da edição: enquanto não bate com a lista, os botões esperam
  const stale = updating || steps.some((s) => byId[slot[s.queue]?.[s.index]]?.card_id !== s.item);
  const move = (step, to) => onSlot({ [step.queue]: moveDeckItem(slot[step.queue], step.index, to) });

  return (
    <dialog ref={ref} className="modal seq-dialog" aria-labelledby="seq-title" onCancel={(e) => { e.preventDefault(); onClose(); }}>
      <h2 id="seq-title">Sequência de compra/venda{who ? ` · ${who}` : ""}</h2>
      <div className="modal-body" aria-busy={stale}>
        <p className="small muted">Sem venda marcada, nada é vendido. A venda só acontece quando o ouro do bolso, somado a ela,
          paga o item. Só itens iniciais podem ser vendidos, pela metade do preço.</p>
        {PHASES.map(([queue, label]) => {
          const rows = steps.map((step, at) => [step, at]).filter(([step]) => step.queue === queue);
          if (!rows.length) return null;
          return (
            <section key={queue} aria-label={label}>
              <h3>{label}</h3>
              <ol className="seq-steps">
                {rows.map(([step, at]) => {
                  const marked = sales.filter(([, target]) => target === step.item);
                  const options = step.problem && step.problem !== "sem espaço" && step.problem !== "espera o item anterior"
                    ? [] : sellable(cat, steps, at, sales);
                  return (
                    <li key={`${step.item}-${step.index}`}>
                      {step.expired.length > 0 && <p className="small muted">Aos 12 min acabam: {step.expired.map(name).join(", ")}</p>}
                      {marked.map(([sold]) => (
                        <p key={sold} className="seq-sale">
                          <span>Vender <b>{name(sold)}</b> <span className="ok">+{format(sellValue(cat.item[sold]))} de ouro</span></span>
                          <button type="button" className="ghost" disabled={stale} aria-label={`Não vender ${name(sold)}`}
                            onClick={() => onSlot({ sales: removeSale(slot, sold, step.item) })}>×</button>
                        </p>
                      ))}
                      <div className="seq-buy">
                        <span className="seq-name">
                          <b>{at + 1}. {name(step.item)}</b>
                          {step.price != null && <span className="small muted">{format(step.price)} de ouro</span>}
                          {step.replaces.length > 0 && <span className="small muted">toma o lugar de {step.replaces.map(name).join(", ")}</span>}
                        </span>
                        <span className="seq-moves">
                          <button type="button" className="ghost" disabled={stale || step.index === 0} aria-label={`Subir ${name(step.item)}`}
                            onClick={() => move(step, step.index - 1)}>↑</button>
                          <button type="button" className="ghost" disabled={stale || step.index === slot[queue].length - 1}
                            aria-label={`Descer ${name(step.item)}`} onClick={() => move(step, step.index + 1)}>↓</button>
                        </span>
                      </div>
                      {step.problem === "sem espaço"
                        ? <p className="small bad" role="status">Sem espaço na mochila: marque uma venda antes deste item, ou ele e os seguintes não entram.</p>
                        : step.problem && <p className="small bad">Não é comprado: {step.problem}</p>}
                      {options.length > 0 && (
                        <select className="seq-pick" value="" disabled={stale} aria-label={`Vender antes de comprar ${name(step.item)}`}
                          onChange={(e) => e.target.value && onSlot({ sales: addSale(slot, e.target.value, step.item) })}>
                          <option value="">Vender antes deste item…</option>
                          {options.map((id) => <option key={id} value={id}>{name(id)} (+{format(sellValue(cat.item[id]))})</option>)}
                        </select>
                      )}
                      <ul className="seq-bag" aria-label={`Mochila depois do passo ${at + 1}`}>
                        {Array.from({ length: cat.rules.max_items ?? 6 }, (_, i) => (
                          <li key={i} className={step.inventory[i] ? "" : "empty"}>{step.inventory[i] ? name(step.inventory[i]) : "—"}</li>
                        ))}
                      </ul>
                    </li>
                  );
                })}
              </ol>
            </section>
          );
        })}
      </div>
      <div className="modal-actions">
        {sales.length > 0 && <button type="button" className="ghost" disabled={stale} onClick={() => onSlot({ sales: [] })}>Tirar todas as vendas</button>}
        <button type="button" className="primary" onClick={onClose}>Pronto</button>
      </div>
    </dialog>
  );
}
