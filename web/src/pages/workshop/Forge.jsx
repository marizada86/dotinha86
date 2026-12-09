import { useState } from "react";
import { api } from "../../api.js";
import { Glyph } from "../../Icons.jsx";
import { EmptyState } from "../../ui.jsx";
import { resetText } from "../../resetText.js";
import { OWN } from "../../ownArt.js";
import { DeckSections, DeckTag, FavoriteItemButton, WorkRow } from "./Row.jsx";

// Forja (PLAN-DOTA86-005): cópia Comum de item descoberto; grátis, com limite diário; não funde nem desmonta.
export default function Forge({ ctx, cards, forge, left, run, places }) {
  const { cat } = ctx;
  const [filter, setFilter] = useState("");
  const favorites = new Set(forge.favorite_items ?? []);
  const readyFavorites = forge.items.filter((x) => favorites.has(x.item_id) && x.forgeable && x.owned).length;
  // A Forja exige a posse (PLAN-DOTA86-022): uma cópia que não seja da Forja. Item descoberto sem a carta aparece, travado.
  const owned = (id) => {
    const cs = cards.filter((c) => c.kind === "item" && c.card_id === id);
    const real = cs.filter((c) => !c.forged).length;
    const forged = cs.length - real;
    const broken = cs.filter((c) => c.durability === 0).length;
    if (!real) return `sem a carta${forged ? ` (só ${forged} ${forged === 1 ? "forjada" : "forjadas"})` : ""}: ganhe ou compre de novo`;
    return `você tem ${real}${forged ? ` + ${forged} ${forged === 1 ? "forjada" : "forjadas"}` : ""}${broken ? ` (${broken} ${broken === 1 ? "quebrado" : "quebrados"})` : ""}`;
  };
  const eligible = forge.items.filter((x) => x.discovered && x.forgeable);
  const list = eligible
    .filter((x) => !filter || cat.item[x.item_id]?.name.toLowerCase().includes(filter.toLowerCase()))
    .sort((a, b) => (Number(b.owned) - Number(a.owned))
      || (Number(favorites.has(b.item_id)) - Number(favorites.has(a.item_id)))
      || cat.item[a.item_id].name.localeCompare(cat.item[b.item_id].name));
  const heldCount = forge.items.filter((x) => x.owned && x.forgeable).length;
  // preço vem da API (economy.FORGE_PRICE), nunca copiado aqui; 0 = grátis
  const COIN = { fragments: "Fragmentos", points: "Pontos" };
  const priceText = (n) => (n ? `${n} ${COIN[forge.currency] ?? forge.currency}` : "Grátis");
  const prices = [...new Set(forge.items.filter((x) => x.forgeable).map((x) => x.price))];
  const priceLine = prices.length === 1 ? `Preço: ${priceText(prices[0])}` : "Preço no botão de cada item";
  const placeOf = (x) => places.byKey.get(`item:${x.item_id}`);
  const mine = list.filter(placeOf);
  const rest = list.filter((x) => !placeOf(x));

  const row = (x) => {
    const name = cat.item[x.item_id].name;
    return (
      <WorkRow key={x.item_id} cat={cat} card={{ id: `forge-${x.item_id}`, kind: "item", card_id: x.item_id, rarity: "common" }}
        name={name} tag={<DeckTag place={placeOf(x)} />}
        state={<span className="small muted">{owned(x.item_id)}</span>}
        action={(
          <>
            <FavoriteItemButton itemId={x.item_id} name={name} favorite={favorites.has(x.item_id)}
              run={run} disabled={!x.owned && !favorites.has(x.item_id)} />
            <button type="button" data-guide="combate.forge-action" disabled={left <= 0 || !x.owned}
              onClick={() => run(() => api("combat/forge", { item_id: x.item_id }), `Forjado: ${name}`)}>
              <Glyph id="anvil" size={14} /> {x.owned ? `Forjar · ${priceText(x.price)}` : "Sem a carta"}
            </button>
          </>
        )} />
    );
  };

  return (
    <section className="panel grid wk">
      {left <= 0 ? (
        <p className="forge-used" role="status">
          <Glyph id="anvil" size={16} /> <b>Forja de hoje usada.</b> Volta {resetText(ctx.me.today.resets_at)}.
        </p>
      ) : (
        <p className="wk-band" role="status">
          <Glyph id="anvil" size={16} /> <b>{left} {left === 1 ? "forja livre" : "forjas livres"} hoje.</b> {priceLine}.
        </p>
      )}
      <details className="wk-how">
        <summary>Como funciona</summary>
        <p className="small muted">
          Fabrica uma cópia Comum de um item que você <b>tem na coleção agora</b> ({heldCount} {heldCount === 1 ? "item serve" : "itens servem"} hoje). {priceLine}; {forge.cap} por dia.
          Cópia da Forja não conta como posse, e quem desmonta ou queima a última cópia de um item perde o direito de forjá-lo até ganhá-lo de novo.
          Cópias forjadas não se fundem nem se desmontam, mas podem ser queimadas. A Forja aceita itens de raridade-base Rara.
          Forjar Favoritas usa a cota disponível, com uma cópia por item na ordem em que você favoritou.
        </p>
      </details>
      <div className="row">
        {eligible.length > 0 && <input type="search" placeholder="filtrar item" value={filter} onChange={(e) => setFilter(e.target.value)} aria-label="Filtrar item" style={{ maxWidth: 320 }} />}
        <button type="button" disabled={left <= 0 || readyFavorites === 0}
          onClick={() => run(() => api("combat/forge-favorites", {}), "Favoritas forjadas.")}>
          <Glyph id="anvil" size={14} /> Forjar Favoritas
        </button>
      </div>
      {list.length === 0
        ? eligible.length > 0
          ? <EmptyState icon="anvil" text="Nenhum item com esse nome." />
          : <EmptyState icon="anvil" art={OWN.journey.anvil} text="Nenhum item forjável na coleção. Abra baús na Loja para ganhar itens."
              action={{ label: "Ir para a Loja", onClick: () => ctx.go("loja") }} />
        : <DeckSections mine={mine} rest={rest} render={row} restOpen={Boolean(filter) || !mine.some((x) => x.owned)} />}
    </section>
  );
}
