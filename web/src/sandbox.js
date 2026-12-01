// Sandbox do playtester (PLAN-DOTA86-011 §2, SPEC-DOTA86-012 PT3a): funções puras.
// O servidor guarda o deck como o retrato v1 do motor (ids do catálogo com raridade, nível e durabilidade).
// O editor de Decks trabalha com ids de carta; aqui cada carta do sandbox vira uma carta "virtual" com id próprio,
// guardada num `pool` { id: carta }, para reaproveitar as lanes, a linha do tempo e o seletor sem mudança.
import { RARITIES } from "./api.js";
import { emptySlots } from "./deck.js";

export const SNAPSHOT_VERSION = 1;
const KINDS = ["pro", "hero", "team", "item"];
let seq = 0;
const nextId = () => `v${++seq}`;

const maxDur = (cat, rarity) => cat.rules?.rarity_durability?.[rarity] ?? 1;

/** Carta virtual do sandbox (formato de `card_json` da API, para Card e cardStats). */
export function makeCard(cat, kind, cardId, rarity = "common", { level = 1, durability } = {}) {
  const c = { id: nextId(), kind, card_id: cardId, rarity };
  if (kind === "pro") Object.assign(c, { level, xp: 0, next_level_xp: null });
  if (kind === "item") Object.assign(c, { durability: durability ?? maxDur(cat, rarity), durability_max: maxDur(cat, rarity), forged: true });
  return c;
}

/** Muda a raridade (e o nível, no pro) de uma carta; o item volta à durabilidade cheia da raridade nova. */
export function retune(cat, card, { rarity, level }) {
  const c = { ...card };
  if (rarity && rarity !== card.rarity) {
    c.rarity = rarity;
    if (c.kind === "item") { c.durability = maxDur(cat, rarity); c.durability_max = c.durability; }
  }
  if (level != null && c.kind === "pro") c.level = Math.max(1, Math.min(cat.rules?.max_level ?? 20, Math.round(level)));
  return c;
}

/** Candidatas do seletor: o catálogo inteiro de um tipo, na raridade e no nível escolhidos para cartas novas. */
export function catalogCards(cat, rarity, level = 1) {
  const out = [];
  for (const kind of KINDS) {
    for (const id of Object.keys(cat[kind] ?? {})) {
      const c = makeCard(cat, kind, id, rarity, { level });
      c.id = `cat:${kind}:${id}`;
      out.push(c);
    }
  }
  return out;
}

/** Cópia nova (id próprio) de uma candidata do seletor: a mesma carta pode entrar em mais de um lugar. */
export const placeCopy = (card) => ({ ...card, id: nextId() });

/** Retrato v1 → { deck (modelo do editor), pool }. */
export function fromSnapshot(cat, snap) {
  if (!snap || snap.v !== SNAPSHOT_VERSION) throw new Error(`Versão de deck desconhecida: ${snap?.v}`);
  const pool = {};
  const put = (c) => { pool[c.id] = c; return c.id; };
  const items = (lst) => (lst ?? []).map(([id, rarity, durability]) => put(makeCard(cat, "item", id, rarity, { durability })));
  const byPos = Object.fromEntries((snap.slots ?? []).map((s) => [s.pos, s]));
  const slots = emptySlots().map(({ position }) => {
    const s = byPos[position];
    if (!s) return { position, pro: null, hero: null, starting: [], items: [] };
    return {
      position,
      pro: s.pro ? put(makeCard(cat, "pro", s.pro, s.pro_rarity, { level: s.level })) : null,
      hero: s.hero ? put(makeCard(cat, "hero", s.hero, s.hero_rarity)) : null,
      starting: items(s.starting),
      items: items(s.items),
    };
  });
  const team = snap.team ? put(makeCard(cat, "team", snap.team, snap.team_rarity)) : null;
  return { deck: { name: snap.name ?? "Sandbox", tactic: snap.tactic ?? "balanced", team_card: team, slots }, pool };
}

/** O que falta para o deck virar retrato (o motor só aceita deck completo). */
export const missingOf = (deck) =>
  deck.slots.flatMap((s) => [!s.pro && `Pos ${s.position}: pro`, !s.hero && `Pos ${s.position}: herói`].filter(Boolean));

/** Modelo do editor → retrato v1. Só para deck completo (ver missingOf). */
export function toSnapshot(deck, pool) {
  const item = (id) => { const c = pool[id]; return [c.card_id, c.rarity, c.durability]; };
  const team = deck.team_card ? pool[deck.team_card] : null;
  return {
    v: SNAPSHOT_VERSION,
    name: deck.name,
    tactic: deck.tactic,
    team: team?.card_id ?? null,
    team_rarity: team?.rarity ?? "common",
    slots: deck.slots.map((s) => {
      const pro = pool[s.pro];
      const hero = pool[s.hero];
      return { pos: s.position, pro: pro.card_id, pro_rarity: pro.rarity, level: pro.level,
        hero: hero.card_id, hero_rarity: hero.rarity, starting: s.starting.map(item), items: s.items.map(item) };
    }),
  };
}

/** Tudo Comum / Tudo Lendário: a mesma raridade em todas as cartas do deck. */
export function setAllRarity(cat, pool, rarity) {
  if (!RARITIES.includes(rarity)) return pool;
  return Object.fromEntries(Object.entries(pool).map(([id, c]) => [id, retune(cat, c, { rarity })]));
}

/** Pool só com as cartas que ainda estão no deck (tirar uma carta não deixa lixo no pool). */
export function prune(deck, pool) {
  const ids = [deck.team_card, ...deck.slots.flatMap((s) => [s.pro, s.hero, ...s.starting, ...s.items])].filter(Boolean);
  return Object.fromEntries(ids.map((id) => [id, pool[id]]));
}
