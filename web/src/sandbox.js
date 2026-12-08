// Sandbox do playtester (PLAN-DOTA86-011 §2, SPEC-DOTA86-012 PT3a): funções puras.
// O servidor guarda o deck como o retrato do motor (ids do catálogo com raridade, nível e durabilidade; v2 traz
// também a durabilidade máxima de cada item, PLAN-DOTA86-017). A v3 inclui a fila do Mid.
// O editor de Decks trabalha com ids de carta; aqui cada carta do sandbox vira uma carta "virtual" com id próprio,
// guardada num `pool` { id: carta }, para reaproveitar as lanes, a linha do tempo e o seletor sem mudança.
import { RARITIES } from "./api.js";
import { emptySlots, itemIds } from "./deck.js";

export const SNAPSHOT_VERSION = 2;
const MID_SNAPSHOT_VERSION = 3;
export const READABLE_VERSIONS = [1, 2, MID_SNAPSHOT_VERSION];
const KINDS = ["pro", "hero", "team", "item"];
let seq = 0;
const nextId = () => `v${++seq}`;

const maxDur = (cat, rarity) => cat.rules?.rarity_durability?.[rarity] ?? 1;          // meio da faixa
/** Faixa da durabilidade máxima da raridade [mín, máx] (PLAN-DOTA86-017). */
export const durRange = (cat, rarity) => cat.rules?.rarity_durability_range?.[rarity] ?? [maxDur(cat, rarity), maxDur(cat, rarity)];
const clamp = (v, [lo, hi]) => Math.max(lo, Math.min(hi, Math.round(v)));

/** Carta virtual do sandbox (formato de `card_json` da API, para Card e cardStats). Item: máximo no meio da faixa. */
export function makeCard(cat, kind, cardId, rarity = "common", { level = 1, durability, durabilityMax } = {}) {
  const c = { id: nextId(), kind, card_id: cardId, rarity };
  if (kind === "pro") Object.assign(c, { level, xp: 0, next_level_xp: null });
  if (kind === "item") {
    const max = durabilityMax ?? maxDur(cat, rarity);
    Object.assign(c, { durability: durability ?? max, durability_max: max, durability_range: durRange(cat, rarity), forged: true });
  }
  return c;
}

/** Muda a raridade (e o nível, no pro; o máximo, no item) de uma carta. Raridade nova: item volta ao meio da faixa,
 *  cheio. Máximo novo (`durabilityMax`): limitado à faixa, cheio. */
export function retune(cat, card, { rarity, level, durabilityMax }) {
  const c = { ...card };
  if (rarity && rarity !== card.rarity) {
    c.rarity = rarity;
    if (c.kind === "item") {
      c.durability = maxDur(cat, rarity); c.durability_max = c.durability; c.durability_range = durRange(cat, rarity);
    }
  }
  if (durabilityMax != null && c.kind === "item") {
    c.durability_max = clamp(durabilityMax, durRange(cat, c.rarity));
    c.durability = c.durability_max;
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

/** Retrato (v1 a v3) → { deck (modelo do editor), pool }. */
export function fromSnapshot(cat, snap) {
  if (!snap || !READABLE_VERSIONS.includes(snap.v)) throw new Error(`Versão de deck desconhecida: ${snap?.v}`);
  const pool = {};
  const put = (c) => { pool[c.id] = c; return c.id; };
  const items = (lst) => (lst ?? []).map(([id, rarity, durability, durabilityMax]) =>
    put(makeCard(cat, "item", id, rarity, { durability, durabilityMax: durabilityMax ?? undefined })));
  const byPos = Object.fromEntries((snap.slots ?? []).map((s) => [s.pos, s]));
  const slots = emptySlots().map((empty) => {
    const { position } = empty;
    const s = byPos[position];
    if (!s) return empty;
    return {
      position,
      pro: s.pro ? put(makeCard(cat, "pro", s.pro, s.pro_rarity, { level: s.level })) : null,
      hero: s.hero ? put(makeCard(cat, "hero", s.hero, s.hero_rarity)) : null,
      starting: items(s.starting),
      mid_items: items(s.mid_items),
      items: items(s.items),
      ...(s.sales?.length ? { sales: s.sales } : {}),
    };
  });
  const team = snap.team ? put(makeCard(cat, "team", snap.team, snap.team_rarity)) : null;
  return { deck: { name: snap.name ?? "Sandbox", tactic: snap.tactic ?? "balanced", team_card: team, slots }, pool };
}

/** O que falta para o deck virar retrato (o motor só aceita deck completo). */
export const missingOf = (deck) =>
  deck.slots.flatMap((s) => [!s.pro && `Pos ${s.position}: pro-player`, !s.hero && `Pos ${s.position}: herói`].filter(Boolean));

/** Modelo do editor → retrato. Só para deck completo (ver missingOf). */
export function toSnapshot(deck, pool) {
  const item = (id) => { const c = pool[id]; return [c.card_id, c.rarity, c.durability, c.durability_max]; };
  const team = deck.team_card ? pool[deck.team_card] : null;
  return {
    v: deck.slots.some((slot) => slot.mid_items?.length) ? MID_SNAPSHOT_VERSION : SNAPSHOT_VERSION,
    name: deck.name,
    tactic: deck.tactic,
    team: team?.card_id ?? null,
    team_rarity: team?.rarity ?? "common",
    slots: deck.slots.map((s) => {
      const pro = pool[s.pro];
      const hero = pool[s.hero];
      return { pos: s.position, pro: pro.card_id, pro_rarity: pro.rarity, level: pro.level,
        hero: hero.card_id, hero_rarity: hero.rarity, starting: s.starting.map(item), items: s.items.map(item),
        ...(s.mid_items?.length ? { mid_items: s.mid_items.map(item) } : {}),
        ...(s.sales?.length ? { sales: s.sales } : {}) };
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
  const ids = [deck.team_card, ...deck.slots.flatMap((s) => [s.pro, s.hero, ...itemIds(s)])].filter(Boolean);
  return Object.fromEntries(ids.map((id) => [id, pool[id]]));
}
