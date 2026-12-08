// Regras de build do combate novo (SPEC-DOTA86-075-A), a mesma conta de engine/dota86/builds.py: os dados vêm do
// catálogo (`rules.builds` e `item.positions`) e `scripts/check_shop.mjs` confere caso a caso com o motor.
// Sem `rules.builds` (chave desligada) nada é barrado e cada item custa o próprio preço.
import { ITEM_QUEUES } from "./deck.js";

export const NOT_ROLE = "fora da função";
const REPEATED = "item repetido";
const SECOND_BOOT = "segunda bota";
const SECOND_BLINK = "segunda Blink";

/** O item é da função desta posição? */
export const forPosition = (item, position) => !item?.positions || item.positions.includes(position);

/** Para cada item da sequência de compra (Início, Mid, Late), o motivo de não valer, ou null. */
export function buildProblems(cat, position, itemIds) {
  const rules = cat.rules?.builds;
  if (!rules) return itemIds.map(() => null);
  const kept = [];
  const some = (list) => kept.some((id) => list.includes(id));
  return itemIds.map((id) => {
    const item = cat.item[id];
    if (!item) return null;
    let why = null;
    if (!forPosition(item, position)) why = NOT_ROLE;
    else if (kept.includes(id)) why = REPEATED;
    else if ((rules.boot_upgrades.includes(id) || id === rules.basic_boot) && some(rules.boot_upgrades)) why = SECOND_BOOT;
    else if ((rules.blink_upgrades.includes(id) || id === rules.basic_blink) && some(rules.blink_upgrades)) why = SECOND_BLINK;
    if (!why) kept.push(id);
    return why;
  });
}

/** Quanto cada item custa na sequência: a evolução cobra a diferença; o que fere regra não custa (null). */
export function buildPrices(cat, itemIds, problems) {
  const upgrades = cat.rules?.builds?.upgrades ?? {};
  const held = [];
  return itemIds.map((id, index) => {
    const item = cat.item[id];
    if (!item || problems[index]) return null;
    let cost = item.cost;
    for (const base of upgrades[id] ?? []) {
      const at = held.indexOf(base);
      if (at < 0) continue;
      cost -= cat.item[base].cost;
      held.splice(at, 1);
    }
    held.push(id);
    return Math.max(0, cost);
  });
}

/** Cada carta de item do slot, na ordem de compra: { id, queue, itemId, problem, price }. */
export function slotRows(cat, slot, byId) {
  const rows = ITEM_QUEUES.flatMap((queue) => (slot?.[queue] ?? []).map((id) => ({ id, queue, itemId: byId[id]?.card_id })));
  const itemIds = rows.map((row) => row.itemId);
  const problems = buildProblems(cat, slot?.position, itemIds);
  const prices = buildPrices(cat, itemIds, problems);
  return rows.map((row, index) => ({ ...row, problem: problems[index], price: prices[index] }));
}

/** Pôr `itemId` no fim da fila criaria um item fora da regra? Devolve o motivo, ou null. */
export function wouldBreak(cat, slot, byId, queue, itemId, keep = null) {
  if (!cat.rules?.builds || !slot) return null;
  const cut = ITEM_QUEUES.indexOf(queue) + 1;
  const of = (queues) => queues.flatMap((q) => (slot[q] ?? []).filter((id) => id !== keep).map((id) => byId[id]?.card_id));
  const before = of(ITEM_QUEUES.slice(0, cut));
  const after = of(ITEM_QUEUES.slice(cut));
  const was = buildProblems(cat, slot.position, [...before, ...after]);
  const now = buildProblems(cat, slot.position, [...before, itemId, ...after]);
  if (now[before.length]) return now[before.length];
  const rest = [...now.slice(0, before.length), ...now.slice(before.length + 1)];
  return rest.find((why, index) => why && !was[index]) ?? null;
}
