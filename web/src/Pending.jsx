import { useEffect, useState } from "react";
import { api } from "./api.js";
import { duplicates, buildAlbum, fusionGroups } from "./album.js";

// Dashboard (SPEC-DOTA86-029): pendências com contagem e atalho. Só mostra; cada ação segue com a própria regra.
export default function Pending({ ctx }) {
  const { me, cat } = ctx;
  const owned = !!me.perks?.includes("dashboard");
  const [data, setData] = useState(null);
  useEffect(() => {
    if (!owned) return;
    Promise.all([api("collection"), api("combat/forge"), api("collections")])
      .then(([cards, forge, sets]) => setData({ cards, forge, sets }), () => {});
  }, [owned, me.fragments, me.points]);
  if (!owned || !data) return null;
  const { cards, forge, sets } = data;
  const t = me.today;
  const album = buildAlbum(cat, cards, new Set(forge.items.filter((i) => i.discovered).map((i) => i.item_id)));
  const rows = [
    [cards.filter((c) => c.kind === "item" && !c.forged && c.durability < c.durability_max).length, "itens desgastados", "Reparar", "#/combate?reparo"],
    [fusionGroups(cards).reduce((n, l) => n + Math.floor(l.length / 2), 0), "pares para fundir", "Fundir", "#/combate?fusao"],
    [duplicates(album).length, "repetidas fora de deck", "Ver", "#/colecao"],
    [t.free_chests_cap - t.free_chests_claimed, "baú grátis", "Abrir", me.perks.includes("quick_open") ? "#/loja?abrir-gratis" : "#/loja"],
    [t.forges_cap - t.forges, "forja do dia", "Forjar", "#/combate?forja"],
    [sets.sets.filter((s) => s.complete && !s.claimed).length, "coleções para resgatar", "Resgatar", "#/colecao?sets"],
    [me.requests?.unseen ?? 0, "respostas de pedidos", "Ver", "#/pedidos"],
  ].filter(([n]) => n > 0);
  return (
    <div className="panel">
      <h3>Pendências</h3>
      {rows.length === 0 ? <p className="muted">Nada pendente.</p> : (
        <ul className="grid" style={{ listStyle: "none", padding: 0, margin: 0, gap: 4 }}>
          {rows.map(([n, what, action, href]) => (
            <li key={what} className="row" style={{ justifyContent: "space-between", minHeight: 40 }}>
              <span><b>{n}</b> {what}</span>
              <a href={href} style={{ minHeight: 40, display: "inline-flex", alignItems: "center" }}>{action}<span className="sr-only">: {what}</span></a>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
