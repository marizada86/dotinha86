// Confere as funções puras do sandbox do playtester (SPEC-DOTA86-012 PT3a, critério U3):
// retrato → editor → retrato devolve o mesmo deck; Tudo Lendário; prune; candidatas do catálogo.
// Uso: npm run test:sandbox
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { indexCatalog } from "../src/api.js";
import { catalogCards, fromSnapshot, missingOf, placeCopy, prune, retune, setAllRarity, toSnapshot } from "../src/sandbox.js";

const path = fileURLToPath(new URL("../../tests/fixtures/card_stats.json", import.meta.url));
const cat = indexCatalog(JSON.parse(readFileSync(path, "utf8")).catalog);
const fails = [];
const eq = (where, got, want) => {
  const g = JSON.stringify(got), w = JSON.stringify(want);
  if (g !== w) fails.push(`${where}:\n  obtido   ${g}\n  esperado ${w}`);
};

const heroes = cat.heroes.map((h) => h.id);
const pro = cat.pros[0].id;
const [i1, i2] = cat.items.map((i) => i.id);
const snap = {
  v: 1, name: "Teste", tactic: Object.keys(cat.tactics)[0], team: cat.teams[0].id, team_rarity: "epic",
  slots: [1, 2, 3, 4, 5].map((pos, k) => ({
    pos, pro, pro_rarity: ["common", "rare", "epic", "legendary", "common"][k], level: k * 4 + 1,
    hero: heroes[k], hero_rarity: "rare", starting: [[i1, "common", 2]], items: k % 2 ? [[i2, "legendary", cat.rules.rarity_durability.legendary], [i1, "rare", 1]] : [],
  })),
};

// U3: retrato v1 (sem máximo) é lido com o máximo no meio da faixa e gravado como v2 (PLAN-DOTA86-017)
const mid = cat.rules.rarity_durability;
const v2 = { ...snap, v: 2, slots: snap.slots.map((s) => ({ ...s,
  starting: s.starting.map(([i, r, d]) => [i, r, d, mid[r]]), items: s.items.map(([i, r, d]) => [i, r, d, mid[r]]) })) };
const { deck, pool } = fromSnapshot(cat, snap);
eq("v1 → v2", toSnapshot(deck, pool), v2);
// ida e volta v2 sem perda (raridade, nível, durabilidade atual e máxima, ordem dos itens, time)
const v2top = { ...v2, slots: v2.slots.map((s) => ({ ...s, starting: s.starting.map(([i, r]) => [i, r, 1, 4]) })) };
const back = fromSnapshot(cat, v2top);
eq("ida e volta v2", toSnapshot(back.deck, back.pool), v2top);
const v3 = { ...v2top, v: 3, slots: v2top.slots.map((s) => s.pos === 1
  ? { ...s, mid_items: [[i1, "common", 2, mid.common]] } : s) };
const midBuild = fromSnapshot(cat, v3);
eq("ida e volta v3 com fila do Mid", toSnapshot(midBuild.deck, midBuild.pool), v3);
eq("prune mantém a fila do Mid", toSnapshot(midBuild.deck, prune(midBuild.deck, midBuild.pool)), v3);

// máximo editável só dentro da faixa, e o item fica cheio
const it = pool[deck.slots[0].starting[0]];
const [lo, hi] = cat.rules.rarity_durability_range[it.rarity];
eq("máximo no topo", [retune(cat, it, { durabilityMax: hi }).durability_max, retune(cat, it, { durabilityMax: hi }).durability], [hi, hi]);
eq("máximo limitado", [retune(cat, it, { durabilityMax: 99 }).durability_max, retune(cat, it, { durabilityMax: 0 }).durability_max], [hi, lo]);
eq("faixa na carta", it.durability_range, [lo, hi]);
eq("completo", missingOf(deck), []);

// deck vazio: o que falta
const empty = fromSnapshot(cat, { v: 1, name: "x", tactic: "balanced", team: null, team_rarity: "common", slots: [] });
eq("falta no vazio", missingOf(empty.deck).length, 10);

// Tudo Lendário: toda carta lendária; item com a durabilidade cheia da raridade
const leg = toSnapshot(deck, setAllRarity(cat, pool, "legendary"));
eq("lendário: time", leg.team_rarity, "legendary");
eq("lendário: pros e heróis", leg.slots.every((s) => s.pro_rarity === "legendary" && s.hero_rarity === "legendary"), true);
eq("lendário: itens", leg.slots.flatMap((s) => [...s.starting, ...s.items]).every(([, r, d, m]) => r === "legendary" && d === mid.legendary && m === mid.legendary), true);
eq("lendário: nível mantido", leg.slots.map((s) => s.level), snap.slots.map((s) => s.level));

// retune: nível limitado a 1..max
const p1 = pool[deck.slots[0].pro];
eq("nível alto", retune(cat, p1, { level: 99 }).level, cat.rules.max_level);
eq("nível baixo", retune(cat, p1, { level: 0 }).level, 1);

// prune: tirar uma carta tira do pool
const d2 = { ...deck, team_card: null };
eq("prune", Object.keys(prune(d2, pool)).length, Object.keys(pool).length - 1);

// candidatas: uma por carta do catálogo, na raridade e nível pedidos; cópia ganha id novo
const cands = catalogCards(cat, "epic", 7);
eq("candidatas", cands.length, cat.heroes.length + cat.items.length + cat.pros.length + cat.teams.length);
eq("candidatas épicas", cands.every((c) => c.rarity === "epic"), true);
eq("pro nv 7", cands.find((c) => c.kind === "pro").level, 7);
const cp = placeCopy(cands[0]);
eq("cópia com id novo", cp.id !== cands[0].id && !cp.id.startsWith("cat:"), true);

// versão desconhecida é recusada
let threw = false;
try { fromSnapshot(cat, { ...snap, v: 4 }); } catch { threw = true; }
eq("versão 4 recusada", threw, true);

if (fails.length) {
  console.error(fails.join("\n"));
  process.exit(1);
}
console.log("ok: sandbox (ida e volta, Tudo Lendário, nível, prune, candidatas, versão)");
