// Regras de tela da Oficina (PLAN-DOTA86-031 §4.1), sem React: onde cada carta está nos decks, a ordem das linhas, os
// contadores das abas e a aba que abre sozinha. Nada aqui decide preço ou limite: isso vem da API.
// Confere: npm run test:workshop
import { itemIds } from "../../deck.js";

export const TRAIN_STEPS = [10, 50, 100];

/** Onde as cartas estão nos decks. `decks` vem de /api/decks, do editado por último para o mais antigo: quando a carta
 *  está em vários, vale o primeiro. byCard: id da cópia → lugar; byKey: "tipo:card_id" → lugar de alguma cópia. */
export function deckPlaces(decks, cards) {
  const byCard = new Map();
  const put = (id, deck, pos) => { if (id != null && !byCard.has(id)) byCard.set(id, { deck, pos }); };
  for (const d of decks ?? []) {
    for (const s of d.slots ?? []) {
      for (const id of [s.pro, s.hero, ...itemIds(s)]) put(id, d.name, s.position);
    }
    put(d.team_card, d.name, null);
  }
  const byKey = new Map();
  const kindKey = new Map((cards ?? []).map((c) => [c.id, `${c.kind}:${c.card_id}`]));
  for (const [id, place] of byCard) {
    const k = kindKey.get(id);
    if (k && !byKey.has(k)) byKey.set(k, place);
  }
  return { byCard, byKey };
}

export const deckLabel = (place) => (place?.pos ? `no deck · Pos ${place.pos}` : "no deck");

export const missing = (c) => c.durability_max - c.durability;
export const isWorn = (c) => c.kind === "item" && c.durability < c.durability_max;

/** Itens gastos: de deck primeiro, depois os que mais perderam. */
// quebrados primeiro (o que some antes vem antes), depois os de deck e os mais gastos
const brokenRank = (c) => (c.durability === 0 ? Date.parse(c.broken_until ?? "") || Number.MAX_SAFE_INTEGER - 1 : Number.MAX_SAFE_INTEGER);
export const repairOrder = (worn) => worn.slice().sort((x, y) => (brokenRank(x) - brokenRank(y)) || (Number(y.in_deck) - Number(x.in_deck)) || (missing(y) - missing(x)));

/** Nível alcançado com o XP total (mesma regra de engine/dota86/economy.level_from_xp; o passo vem de cat.rules). */
export function levelFromXp(xp, step, max) {
  let level = 1, need = step;
  while (level < max && xp >= need) { xp -= need; level += 1; need = step * level; }
  return level;
}

/** XP andado dentro do nível atual: { have, need }, ou null no nível máximo. */
export function xpToNext(c, step, max) {
  if (c.level >= max) return null;
  const base = (step * c.level * (c.level - 1)) / 2;
  return { have: Math.max(0, c.xp - base), need: step * c.level };
}

/** Pro-player Comum não ganha XP (mesma regra de engine/dota86/economy.pro_levels_up; o servidor é quem recusa). */
export const levelsUp = (c) => c.rarity !== "common";

/** Ainda adianta treinar hoje: abaixo do teto de nível da cópia e com limite para a menor opção. */
export const canTrain = (c, cap, daily, perFragment) => levelsUp(c) && c.level < cap && daily - (c.trained_today ?? 0) >= TRAIN_STEPS[0] * perFragment;

/** O que pede ação em cada aba, e a aba que abre quando o endereço não diz qual. */
export function summary({ cards, pairs, forge, fragments, fuseCost, capOf, daily, perFragment }) {
  const forgeLeft = Math.max(0, forge.cap - forge.today);
  const forgeable = forge.items.some((x) => x.owned && x.forgeable);
  const forges = forgeable ? forgeLeft : 0;
  const deckWorn = cards.filter((c) => isWorn(c) && c.in_deck && !c.forged).length;
  const trainable = cards.filter((c) => c.kind === "pro" && c.in_deck && canTrain(c, capOf(c), daily, perFragment)).length;
  const tab = deckWorn ? "reparo"
    : pairs.some((l) => fuseCost(l[0]) <= fragments) ? "fusao"
      : "forja";
  return { forges, deckWorn, pairs: pairs.length, trainable, tab };
}
