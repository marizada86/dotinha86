import { useEffect, useRef, useState } from "react";
import { api, cardInfo } from "./api.js";
import { Glyph } from "./Icons.jsx";

// Ações Quick (SPEC-DOTA86-028): um clique, sem janela, com o custo ou o ganho no botão. Só aparecem com a Melhoria.
export function useQuick(ctx, reload) {
  const busy = useRef(false);
  return async (path, body, msg) => {
    if (busy.current) return;
    busy.current = true;
    try {
      await api(`combat/${path}`, body);
      ctx.notify(msg);
      await reload();
      await ctx.refresh();
    } catch (e) { ctx.notify(e.message, "error"); }
    busy.current = false;
  };
}

export function QuickRepair({ ctx, card, name, run }) {
  const cost = (card.durability_max - card.durability) * ctx.me.prices.repair_per_point;
  return (
    <button type="button" className="small" disabled={ctx.me.fragments < cost}
      onClick={() => run("quick-repair", { card: card.id }, `${name} reparado`)}>
      Reparar{name ? <span className="sr-only"> {name}</span> : null} · {cost} <Glyph id="crystal" size={12} /><span className="sr-only"> Fragmentos</span>
    </button>
  );
}

// Rara ou melhor: segurar meio segundo, no mouse, no toque ou no teclado.
export function HoldButton({ hold, onFire, children, ...rest }) {
  const timer = useRef(null);
  const stop = () => { clearTimeout(timer.current); timer.current = null; };
  const start = () => { stop(); timer.current = setTimeout(onFire, 500); };
  useEffect(() => stop, []);
  if (!hold) return <button type="button" {...rest} onClick={onFire}>{children}</button>;
  return (
    <button type="button" {...rest} onPointerDown={start} onPointerUp={stop} onPointerLeave={stop} onPointerCancel={stop}
      onKeyDown={(e) => { if ((e.key === "Enter" || e.key === " ") && !e.repeat) { e.preventDefault(); start(); } }}
      onKeyUp={stop} onContextMenu={(e) => e.preventDefault()}>
      {children} <small>(segure)</small>
    </button>
  );
}

/** Reparo item a item nos avisos de desgaste (Decks e Início). */
export function QuickRepairList({ ctx, ids, onDone }) {
  const [cards, setCards] = useState([]);
  const owned = !!ctx.me.perks?.includes("quick_repair");
  const load = async () => setCards(await api("collection"));
  const wanted = ids.join();
  useEffect(() => { if (owned) load().catch(() => {}); }, [owned, wanted]); // eslint-disable-line react-hooks/exhaustive-deps
  const run = useQuick(ctx, async () => { await load(); await onDone(); });
  if (!owned) return null;
  const worn = cards.filter((c) => ids.includes(c.id) && c.durability < c.durability_max);
  if (!worn.length) return null;
  return (
    <details style={{ width: "100%" }}>
      <summary className="small" style={{ minHeight: 40, display: "flex", alignItems: "center", cursor: "pointer" }}>Reparar um a um ({worn.length})</summary>
      <ul className="row" style={{ listStyle: "none", padding: 0, margin: 0 }}>
        {worn.map((c) => {
          const name = cardInfo(ctx.cat, c).name;
          return <li key={c.id} className="row"><span className="small">{name}</span><QuickRepair ctx={ctx} card={c} name="" run={run} /></li>;
        })}
      </ul>
    </details>
  );
}
