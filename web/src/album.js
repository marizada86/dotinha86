// Álbum da Coleção (PLAN-DOTA86-008 §2.3, SPEC-DOTA86-009 fase 4). Funções puras sobre o catálogo e as cópias.
//
// Descoberta: item = registro permanente da Forja (ItemDiscovery, via GET /api/combat/forge); herói, pro e time =
// ter ao menos uma cópia agora (ainda não há registro permanente para eles; ver UI-r4).
import { RARITIES } from "./api.js";
import { attrOf } from "./art.js";
import { cardStats } from "./cardStats.js";

export const KINDS = ["hero", "pro", "item", "team"];
const LIST = { hero: "heroes", pro: "pros", item: "items", team: "teams" };

/** Poder para ordenar dentro do mesmo tipo (escalas diferentes entre tipos). */
export function cardPower(cat, c) {
  const st = cardStats(cat, c);
  if (c.kind === "item") return (cat.item[c.card_id]?.cost ?? 0) * st.potential;
  if (c.kind === "hero") return Object.values(st.phases ?? {}).reduce((a, b) => a + b, 0);
  if (c.kind === "pro") return Math.min(st.level ?? 1, st.cap ?? 1);
  return st.potential;
}

// Cópia que representa a pilha: a melhor para jogar (maior nível, mais durabilidade, fora de deck por último).
function representative(copies) {
  return [...copies].sort((a, b) => (b.level ?? 0) - (a.level ?? 0) || (b.durability ?? 0) - (a.durability ?? 0) || a.id - b.id)[0];
}

/**
 * Monta o álbum: uma entrada por carta do catálogo, com as pilhas (por raridade) que o jogador tem.
 * Devolve [{ kind, card_id, def, discovered, stacks: [{ key, rarity, copies, rep }] }].
 */
export function buildAlbum(cat, cards, discoveredItems) {
  const byCard = new Map();
  for (const c of cards) {
    const k = `${c.kind}:${c.card_id}`;
    if (!byCard.has(k)) byCard.set(k, []);
    byCard.get(k).push(c);
  }
  const out = [];
  for (const kind of KINDS) {
    for (const def of cat[LIST[kind]]) {
      const copies = byCard.get(`${kind}:${def.id}`) ?? [];
      const stacks = RARITIES.slice().reverse().map((rarity) => {
        const cs = copies.filter((c) => c.rarity === rarity);
        return cs.length ? { key: `${kind}:${def.id}:${rarity}`, rarity, copies: cs, rep: representative(cs) } : null;
      }).filter(Boolean);
      const discovered = stacks.length > 0 || (kind === "item" && discoveredItems.has(def.id));
      out.push({ kind, card_id: def.id, def, discovered, stacks });
    }
  }
  return out;
}

export function progress(album) {
  const by = Object.fromEntries(KINDS.map((k) => [k, { found: 0, total: 0 }]));
  for (const e of album) { by[e.kind].total += 1; if (e.discovered) by[e.kind].found += 1; }
  const all = Object.values(by).reduce((a, x) => ({ found: a.found + x.found, total: a.total + x.total }), { found: 0, total: 0 });
  return { ...by, all };
}

/** Cartas com que esta combina, para o detalhe (C4 do PLAN-DOTA86-009). */
export function combos(cat, entry, ownedIds) {
  const has = (kind, id) => ownedIds.has(`${kind}:${id}`);
  const def = entry.def;
  if (entry.kind === "hero") {
    const pros = cat.pros.filter((p) => p.signature_pool.includes(def.id)).map((p) => ({ name: p.name, owned: has("pro", p.id), why: `assinatura (Pos ${p.position})` }));
    const attr = def.attr;
    const items = cat.items.filter((i) => i.tier === "complete" && (i.category === attr || i.category === "universal" || attr === "uni"))
      .sort((a, b) => (b.attrs[attr] ?? 0) - (a.attrs[attr] ?? 0)).slice(0, 4)
      .map((i) => ({ name: i.name, owned: has("item", i.id), why: "item do atributo dele" }));
    return [...pros, ...items];
  }
  if (entry.kind === "pro") {
    const heroes = def.signature_pool.map((h) => ({ name: cat.hero[h]?.name ?? h, owned: has("hero", h), why: "herói de assinatura (+15%)" }));
    const team = cat.team[def.team];
    return [...heroes, ...(team ? [{ name: team.name, owned: has("team", team.id), why: `time (${team.edition})` }] : [])];
  }
  if (entry.kind === "team") {
    return cat.pros.filter((p) => p.team === def.id).sort((a, b) => a.position - b.position)
      .map((p) => ({ name: p.name, owned: has("pro", p.id), why: `Pos ${p.position}` }));
  }
  if (entry.kind === "item") {
    const cat2 = def.category === "universal" ? "uni" : def.category;
    return cat.heroes.filter((h) => cat2 === "uni" || h.attr === cat2).slice(0, 6)
      .map((h) => ({ name: h.name, owned: has("hero", h.id), why: cat2 === "uni" ? "serve a qualquer herói" : "mesmo atributo" }));
  }
  return [];
}

/** Repetidas para desmontar: em cada pilha, todas menos a melhor, fora de deck e da defesa, não forjadas e não travadas. */
export function duplicates(album) {
  const ids = [];
  for (const e of album) {
    for (const s of e.stacks) {
      for (const c of s.copies) if (c.id !== s.rep.id && !c.in_deck && !c.in_defense && !c.forged && !c.locked) ids.push(c.id);
    }
  }
  return ids;
}

/** Motivo de uma cópia não poder ser desmontada (ou null). */
export const lockReason = (c) => (c.in_defense ? "está na defesa" : c.in_deck ? "está num deck" : c.forged ? "cópia da Forja não se desmonta" : c.locked ? "carta travada" : null);

/** Cópias que podem entrar numa fusão: fora de deck e da defesa, não forjadas, não travadas e não Lendárias. */
export const fusible = (c) => !c.in_deck && !c.in_defense && !c.forged && !c.locked && c.rarity !== "legendary";

/** Grupos fundíveis (mesma carta e raridade, 2 cópias ou mais); cada grupo rende `floor(n / 2)` pares. */
export function fusionGroups(cards) {
  const g = {};
  for (const c of cards ?? []) if (fusible(c)) (g[`${c.kind}:${c.card_id}:${c.rarity}`] ??= []).push(c);
  return Object.values(g).filter((l) => l.length >= 2);
}

/** Quantos pares uma pilha do álbum permite fundir agora. */
export const fusePairsOfStack = (s) => (s ? Math.floor(s.copies.filter(fusible).length / 2) : 0);

// Selo NOVA (bíblia §6.4): cópias que o jogador ainda não viu no detalhe. Guardado no navegador, por conta.
const seenKey = (user) => `dota86:vistas:${user}`;
export function loadSeen(user, cards) {
  // limpeza (PLAN-DOTA86-022 N1): versões antigas guardavam a chave com o e-mail da conta; apaga as que têm "@"
  try {
    for (const k of Object.keys(window.localStorage)) if (k.startsWith("dota86:vistas:") && k.includes("@")) window.localStorage.removeItem(k);
  } catch { /* sem armazenamento */ }
  const raw = window.localStorage.getItem(seenKey(user));
  if (raw == null) {                     // primeira visita: tudo o que já existe conta como visto
    const all = new Set(cards.map((c) => c.id));
    window.localStorage.setItem(seenKey(user), JSON.stringify([...all]));
    return all;
  }
  try { return new Set(JSON.parse(raw)); } catch { return new Set(); }
}
export function markSeen(user, seen, ids) {
  const next = new Set(seen);
  ids.forEach((id) => next.add(id));
  window.localStorage.setItem(seenKey(user), JSON.stringify([...next]));
  return next;
}

/** Filtros por chip: atributo (herói/item), posição (herói/pro), estado. */
export function matches(cat, entry, f) {
  if (f.rarity && !entry.stacks.some((s) => s.rarity === f.rarity)) return false;
  if (f.attr) {
    if (entry.kind !== "hero" && entry.kind !== "item") return false;
    const a = entry.kind === "hero" ? entry.def.attr : entry.def.category === "universal" ? "uni" : entry.def.category;
    if (a !== f.attr) return false;
  }
  if (f.pos) {
    if (entry.kind === "hero" && !entry.def.positions.includes(f.pos)) return false;
    if (entry.kind === "pro" && entry.def.position !== f.pos) return false;
    if (entry.kind !== "hero" && entry.kind !== "pro") return false;
  }
  if (f.state === "owned" && !entry.stacks.length) return false;
  if (f.state === "missing" && entry.discovered) return false;
  if (f.state === "deck" && !entry.stacks.some((s) => s.copies.some((c) => c.in_deck))) return false;
  if (f.state === "worn" && !entry.stacks.some((s) => s.copies.some((c) => c.durability_max && c.durability < c.durability_max))) return false;
  if (f.state === "fuse" && !entry.stacks.some((s) => fusePairsOfStack(s) > 0)) return false;           // PLAN-019 S-001
  if (f.state === "dups" && entry.stacks.reduce((n, s) => n + s.copies.length, 0) < 2) return false;     // 2 cópias ou mais da mesma carta
  if (f.state === "locked" && !entry.stacks.some((s) => s.copies.some((c) => c.locked))) return false;
  if (f.q && !entry.def.name.toLowerCase().includes(f.q.toLowerCase())) return false;
  return true;
}

export { attrOf };
