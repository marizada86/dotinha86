// Lojas da preparação (PLAN-DOTA86-060 B-018): o que cada fila do build pode comprar e o que a tela mostra de cada item.
// Funções puras. A elegibilidade é a mesma regra do seletor de itens (`sellsIn`, em deck.js), que vem do motor
// (`build_lists` do catálogo); nada é copiado aqui.
import { RARITIES } from "./api.js";
import { brokenDeadline, isBroken } from "./brokenItem.js";
import { buildPrices, forPosition, slotRows, wouldBreak } from "./buildRules.js";
import { ATTR_LABEL } from "./cardStats.js";
import { queueCapacity, sellsIn, usedIds } from "./deck.js";

/** Uma loja por fila do build. `phase` é o nome da fila na tela; `open` é o botão que abre a loja. */
export const SHOP_INFO = {
  starting: { phase: "Início", title: "Loja inicial", open: "Abrir Loja", add: "Item inicial" },
  mid_items: { phase: "Mid", title: "Loja do fim do Early", open: "Abrir Loja", add: "Item de mid game" },
  items: { phase: "Late", title: "Loja Secreta", open: "Abrir Loja Secreta", add: "Item de late game" },
};
export const SHOP_ORDER = ["starting", "mid_items", "items"];
const CATEGORY_ORDER = ["str", "agi", "int", "uni"];
const rarityRank = (rarity) => RARITIES.indexOf(rarity);
const attrKey = (category) => (category === "universal" ? "uni" : category);

/** Entre as cópias livres de um item, a que a loja entrega: uma que funcione, a menos gasta, a mais rara. */
export function bestCopy(copies) {
  return [...copies].sort((a, b) => (b.durability > 0) - (a.durability > 0) || b.durability - a.durability
    || rarityRank(b.rarity) - rarityRank(a.rarity) || a.id - b.id)[0] ?? null;
}

/**
 * O estoque de uma loja para uma posição do rascunho: um registro por item da coleção que a fila aceita.
 * Devolve { queue, entries, categories, capacity, used, full, goldLeft }.
 * - entries: { id, name, cost, category, copies, owned, card, available, reason, tags } ordenadas (disponíveis primeiro).
 * - reason: por que não dá para escolher (todas as cópias no deck, à venda no Mercado, ou fere uma regra de build).
 *   Vazio quando dá. Com o combate novo, item de outra função nem aparece.
 * - tags: avisos que não impedem a escolha (quebrado, desgaste, abaixo do potencial, passa do ouro inicial, combina).
 * `cards` é a coleção (com `reserved` nas cartas em lance ou à venda) e `heroCard` a carta do herói da posição.
 */
export function shopStock(cat, cards, deck, { position, queue, heroCard = null }) {
  const slot = deck.slots.find((entry) => entry.position === position);
  const rules = cat.rules;
  const inDeck = usedIds(deck);
  const byId = Object.fromEntries(cards.map((card) => [card.id, card]));
  const rows = slotRows(cat, slot, byId);
  const spent = rows.filter((row) => row.queue === "starting").reduce((sum, row) => sum + (row.price ?? 0), 0);
  const held = rows.filter((row) => !row.problem).map((row) => row.itemId);
  const goldLeft = queue === "starting" ? rules.starting_gold - spent : null;
  const heroAttr = heroCard ? attrKey(cat.hero[heroCard.card_id]?.attr) : null;
  const groups = new Map();
  for (const card of cards) {
    if (card.kind !== "item") continue;
    const def = cat.item[card.card_id];
    if (!sellsIn(def, queue, rules.starting_gold) || !forPosition(def, position)) continue;
    const group = groups.get(card.card_id) ?? { def, owned: 0, free: [], reserved: 0, placed: 0 };
    group.owned += 1;
    if (card.reserved) group.reserved += 1;
    else if (inDeck.has(card.id)) group.placed += 1;
    else group.free.push(card);
    groups.set(card.card_id, group);
  }
  const entries = [...groups].map(([id, { def, owned, free, reserved, placed }]) => {
    const working = free.filter((c) => !isBroken(c));
    const brokenCopy = free.find(isBroken);
    let card = bestCopy(working);
    const broken = card ? wouldBreak(cat, slot, byId, queue, id) : null;
    // com a base já na build, a evolução cobra só a diferença
    const price = buildPrices(cat, [...held, id], []).at(-1) ?? def.cost;
    const category = attrKey(def.category);
    const tags = [];
    let reason = "";
    if (broken) {
      reason = `Regra de build: ${broken}`;
      card = null;
    } else if (!card) {
      if (brokenCopy) reason = `Quebrado: conserte na Oficina${brokenDeadline(brokenCopy) ? ` · ${brokenDeadline(brokenCopy)}` : ""}`;
      else reason = reserved && !placed ? "À venda ou em lance no Mercado" : "Todas as cópias já estão no deck";
    } else {
      if (card.durability < card.durability_max) tags.push({ tone: "warn", text: `Desgaste ${card.durability}/${card.durability_max}` });
      if (def.required_rarity && rarityRank(card.rarity) < rarityRank(def.required_rarity)) tags.push({ tone: "muted", text: "Abaixo do potencial" });
      if (price < def.cost) tags.push({ tone: "ok", text: `Evolução: paga ${price.toLocaleString("pt-BR")}` });
      if (goldLeft != null && price > goldLeft) tags.push({ tone: "muted", text: "Passa do ouro inicial · compra no Mid" });
      if (heroAttr && (category === heroAttr || category === "uni" || heroAttr === "uni")) tags.push({ tone: "ok", text: "Combina com o herói" });
    }
    return { id, name: def.name, cost: def.cost, category, copies: working.length, owned, card, available: Boolean(card), reason, tags };
  });
  const cheapFirst = queue === "starting";
  entries.sort((a, b) => (b.available - a.available) || (cheapFirst ? a.cost - b.cost : b.cost - a.cost) || a.name.localeCompare(b.name, "pt-BR"));
  const categories = CATEGORY_ORDER.filter((key) => entries.some((entry) => entry.category === key)).map((key) => ({ key, label: ATTR_LABEL[key] }));
  const capacity = queueCapacity(slot ?? {}, queue, rules.max_items ?? 6);
  const used = slot?.[queue]?.length ?? 0;
  return { queue, entries, categories, capacity, used, full: used >= capacity, goldLeft };
}

/** Filtros da loja: busca pelo nome e categoria (null = todas). Mantém a ordem do estoque. */
export function filterStock(entries, text, category) {
  const term = text.trim().toLowerCase();
  return entries.filter((entry) => (!category || entry.category === category) && (!term || entry.name.toLowerCase().includes(term)));
}

/** Texto das cópias na tile. */
export const copiesText = (entry) => (entry.copies === 1 ? "1 cópia" : `${entry.copies} cópias`);
