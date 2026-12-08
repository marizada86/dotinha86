// Montagem do deck (SPEC-DOTA86-009 fase 2): textos e ordenação do seletor de carta.
// Funções puras; os números vêm de cat.rules (motor), nunca copiados aqui.
import { RARITIES } from "./api.js";
import { attrOf } from "./art.js";
import { forPosition, wouldBreak } from "./buildRules.js";
import { ATTR_SHORT, PHASE_LABEL, cardStats, fmt1, fmtPct } from "./cardStats.js";

export const POS_NAME = { 1: "Safe", 2: "Mid", 3: "Off", 4: "Suporte", 5: "Hard suporte" };
export const ITEM_QUEUES = ["starting", "mid_items", "items"];
export const emptySlots = () => [1, 2, 3, 4, 5].map((position) => ({ position, pro: null, hero: null, starting: [], mid_items: [], items: [] }));
export const normalizeDeck = (deck) => ({ ...deck, slots: deck.slots.map((slot) => ({ starting: [], mid_items: [], items: [], ...slot })) });
export const itemIds = (slot) => ITEM_QUEUES.flatMap((queue) => slot[queue] ?? []);
/** "Limpar inventário" (Preparar desafio): tira os itens só do herói selecionado. As cartas seguem na coleção. */
export const clearItems = (deck, position) => ({ ...deck, slots: deck.slots.map((slot) =>
  slot.position === position ? { ...slot, starting: [], mid_items: [], items: [] } : slot) });
export function queueCapacity(slot, queue, max) {
  if (queue === "items") return max;
  return max - (slot[queue === "starting" ? "mid_items" : "starting"]?.length ?? 0);
}

const defaultQueue = (item) => item?.tier === "initial" ? "starting" : "items";
function fitsQueue(item, queue) {
  return Boolean(item && (item.build_lists ? item.build_lists.includes(queue) : defaultQueue(item) === queue));
}
/** O que cada loja da preparação vende: a fila aceita o item (regra do motor, vinda em build_lists) e, no Início, o
 * item cabe no ouro inicial. É a única regra de elegibilidade das lojas e do seletor de itens. */
export const sellsIn = (item, queue, startingGold) => fitsQueue(item, queue) && (queue !== "starting" || item.cost <= startingGold);
export function moveDeckItem(items, from, to) {
  if (to < 0 || to >= items.length || from === to) return items;
  const ordered = [...items];
  const [item] = ordered.splice(from, 1);
  ordered.splice(to, 0, item);
  return ordered;
}
const gold = (n) => Math.round(n).toLocaleString("pt-BR");
const signed = (x) => `${x >= 0 ? "+" : "−"}${fmtPct(Math.abs(x))}`;

/** Uma linha sobre o que a tática faz, a partir dos números do motor. */
export function tacticText(rules, key) {
  const t = rules?.tactics?.[key];
  if (!t) return "";
  const parts = [];
  const mults = Object.entries(t.mult);
  if (mults.every(([, v]) => v === mults[0][1])) parts.push(`${signed(mults[0][1] - 1)} de poder em todas as fases`);
  else parts.push(mults.filter(([, v]) => v !== 1).map(([ph, v]) => `${PHASE_LABEL[ph]} ${signed(v - 1)}`).join(" · "));
  const push = Object.entries(t.push_mult).filter(([, v]) => v > 1);
  if (push.length) parts.push(`push ${signed(push[0][1] - 1)} no ${push.map(([ph]) => PHASE_LABEL[ph]).join(" e no ")}`);
  const farm = Object.entries(t.gold_mult).filter(([, v]) => v > 1);
  if (farm.length) parts.push(`farm ×${fmt1(farm[0][1])} no ${farm.map(([ph]) => PHASE_LABEL[ph]).join(" e no ")}`);
  if (t.tower_gold) parts.push(`+${t.tower_gold} de ouro por herói a cada duelo vencido`);
  if (t.mid_lane_weight > 1) parts.push(`duelo do mid vale ×${fmt1(t.mid_lane_weight)}`);
  return parts.join(" · ");
}

/** Ids de carta usados no rascunho, menos `keep` (a carta que está sendo trocada). */
export function usedIds(deck, keep) {
  const s = new Set(deck.team_card ? [deck.team_card] : []);
  for (const sl of deck.slots) [sl.pro, sl.hero, ...itemIds(sl)].forEach((x) => x && s.add(x));
  if (keep) s.delete(keep);
  return s;
}

const rarityRank = (c) => RARITIES.indexOf(c.rarity);

/** Onde a Coleção deixa a carta escolhida para a tela de Decks pegar: { id, pos }. */
export const USE_CARD_KEY = "dota86.use-card";

/**
 * "Usar no deck" (Coleção, modo Combate): coloca a carta na posição, tirando-a de onde estivesse. Não salva.
 * Devolve { deck } ou { error } quando a lista de itens já está cheia.
 */
export function placeCard(cat, deck, card, position, max = cat.rules?.max_items ?? 6, queue, byId = null) {
  if (card.kind === "team") return { deck: { ...deck, team_card: card.id } };
  const without = (list) => list.filter((x) => x !== card.id);
  const slots = deck.slots.map((s) => ({ ...s, pro: s.pro === card.id ? null : s.pro, hero: s.hero === card.id ? null : s.hero,
    starting: without(s.starting), mid_items: without(s.mid_items ?? []), items: without(s.items) }));
  const slot = slots.find((s) => s.position === position);
  if (!slot) return { error: "Posição inválida" };
  if (card.kind === "item") {
    const item = cat.item[card.card_id];
    const list = queue ?? defaultQueue(item);
    if (!fitsQueue(item, list)) return { error: "Item indisponível nessa fase" };
    const why = !forPosition(item, position) ? "fora da função" : byId && wouldBreak(cat, slot, byId, list, card.card_id);
    if (why) return { error: `${item.name} fere as regras de build: ${why}` };
    const capacity = queueCapacity(slot, list, max);
    if (slot[list].length >= capacity) return { error: `Limite de itens na posição ${position}: tire um antes` };
    slot[list] = [...slot[list], card.id];
  } else slot[card.kind] = card.id;
  return { deck: { ...deck, slots } };
}

/**
 * Candidatas para um lugar do deck, ordenadas pelo sinal, cada uma com o motivo.
 * place: { kind: "pro" | "hero" | "team" | "item", position?, tier? }. Devolve [{ card, reason }].
 */
export function candidates(cat, cards, deck, place, keep) {
  const rules = cat.rules;
  const used = usedIds(deck, keep);
  const free = cards.filter((c) => c.kind === place.kind && !used.has(c.id));
  const slot = deck.slots.find((s) => s.position === place.position);
  const byId = Object.fromEntries(cards.map((c) => [c.id, c]));
  const out = [];

  if (place.kind === "pro") {
    for (const c of free) {
      const st = cardStats(cat, c);
      const own = st.position === place.position;
      out.push({ card: c, rank: [own ? 0 : 1, -Math.min(st.level, st.cap), -rarityRank(c)],
        reason: own ? `Pos ${place.position} é a posição dele · nv ${Math.min(st.level, st.cap)}/${st.cap}`
          : `joga na Pos ${st.position}: ${signed(rules.pro_off_position - 1)} aqui` });
    }
  }

  if (place.kind === "hero") {
    const pro = slot?.pro && cat.pro[byId[slot.pro]?.card_id];
    const otherHeroes = new Set(deck.slots.filter((s) => s.position !== place.position && s.hero)
      .map((s) => byId[s.hero]?.card_id));
    for (const c of free) {
      if (otherHeroes.has(c.card_id)) continue;            // o mesmo herói não entra duas vezes no time
      const def = cat.hero[c.card_id];
      const st = cardStats(cat, c);
      const sig = pro?.signature_pool.includes(c.card_id);
      const apt = def.positions.includes(place.position);
      const best = Math.max(...Object.values(st.phases));
      let reason = sig ? `assinatura de ${pro.name}: ${signed(rules.syn_signature - 1)}`
        : apt ? `apto para Pos ${place.position}` : `fora de posição: ${signed(rules.syn_inapt - 1)}`;
      if (st.below) reason += ` · potencial ${Math.round(st.potential * 100)}%`;
      out.push({ card: c, reason, rank: [sig ? 0 : apt ? 1 : 2, st.below ? 1 : 0, -best] });
    }
  }

  if (place.kind === "item") {
    const hero = slot?.hero && byId[slot.hero];
    const heroAttr = hero ? attrOf(cat, hero) : null;
    for (const c of free) {
      const def = cat.item[c.card_id];
      const queue = place.queue ?? (place.tier === "initial" ? "starting" : "items");
      if (!sellsIn(def, queue, rules.starting_gold) || c.durability === 0) continue;     // quebrado não se equipa (PLAN-063)
      if (!forPosition(def, place.position) || wouldBreak(cat, slot, byId, queue, c.card_id, keep)) continue;
      const st = cardStats(cat, c);
      const cat2 = st.category;
      const fits = heroAttr && (cat2 === heroAttr || cat2 === "uni" || heroAttr === "uni");
      const main = st.attrs[0];
      let reason = `${main ? `+${fmt1(main.value)} ${ATTR_SHORT[main.attr]} · ` : ""}${gold(def.cost)} de ouro`;
      if (fits) reason += " · combina com o herói";
      out.push({ card: c, reason, rank: [0, fits ? 0 : 1, queue === "starting" ? def.cost : -def.cost] });
    }
  }

  if (place.kind === "team") {
    const deckTeams = deck.slots.map((s) => s.pro && cat.pro[byId[s.pro]?.card_id]?.team).filter(Boolean);
    for (const c of free) {
      const n = deckTeams.filter((t) => t === c.card_id).length;
      const st = cardStats(cat, c);
      const bonus = n >= 2 ? st.bonusByCount[n] : 0;
      out.push({ card: c, rank: [-n, -rarityRank(c)],
        reason: n >= 2 ? `${n} pro-players deste time no deck → +${fmtPct(bonus)} de poder` : `${n} pro-player${n === 1 ? "" : "s"} deste time no deck (bônus a partir de 2)` });
    }
  }

  const cmp = (a, b) => {
    for (let i = 0; i < a.rank.length; i++) if (a.rank[i] !== b.rank[i]) return a.rank[i] - b.rank[i];
    return 0;
  };
  return out.sort(cmp);
}

export const SYNERGY_TAG = (label) => (label?.startsWith("assinatura") ? "ok" : label?.startsWith("fora") || label?.includes("deslocado") ? "bad" : "");
