// Confere cardStats (front) contra tests/fixtures/card_stats.json (números do motor). SPEC-DOTA86-010 C1, K1.
// Uso: npm run test:cards   (o fixture é gerado por `python tools/card_stats_fixture.py`)
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { indexCatalog } from "../src/api.js";
import { cardStats } from "../src/cardStats.js";

const path = fileURLToPath(new URL("../../tests/fixtures/card_stats.json", import.meta.url));
const fx = JSON.parse(readFileSync(path, "utf8"));
const cat = indexCatalog(fx.catalog);
const EPS = 1e-9;
const fails = [];

function eq(where, got, want) {
  if (want === null || typeof want !== "number") {
    if (got !== want) fails.push(`${where}: ${JSON.stringify(got)} ≠ ${JSON.stringify(want)}`);
  } else if (typeof got !== "number" || Math.abs(got - want) > EPS) {
    fails.push(`${where}: ${got} ≠ ${want}`);
  }
}

for (const { card, expected: e } of fx.cases) {
  const s = cardStats(cat, card);
  const id = `${card.kind}:${card.card_id}@${card.rarity}`;
  eq(`${id} potential`, s.potential, e.potential);
  if (card.kind === "hero") {
    for (const ph of Object.keys(e.phases)) eq(`${id} ${ph}`, s.phases[ph], e.phases[ph]);
    eq(`${id} push`, s.push, e.push);
    eq(`${id} farm`, s.farm, e.farm);
  } else if (card.kind === "item") {
    const got = Object.fromEntries(s.attrs.map((a) => [a.attr, a.value]));
    eq(`${id} nº de atributos`, Object.keys(got).length, Object.keys(e.attrs).length);
    for (const k of Object.keys(e.attrs)) eq(`${id} ${k}`, got[k], e.attrs[k]);
    eq(`${id} push`, s.push, e.push);
    eq(`${id} passiva`, s.passive ? s.passive.value : null, e.passive_value);
  } else if (card.kind === "pro") {
    eq(`${id} teto`, s.cap, e.cap);
    eq(`${id} bônus de nível`, s.levelBonus, e.levelBonus);
    eq(`${id} bônus de assinatura`, s.signatureBonus, e.signatureBonus);
  } else if (card.kind === "team") {
    eq(`${id} fase favorecida`, s.favored, e.favored);
    eq(`${id} bônus de assinatura`, s.signatureBonus, e.signatureBonus);
    for (const n of Object.keys(e.bonusByCount)) eq(`${id} bônus ${n} pros`, s.bonusByCount[n], e.bonusByCount[n]);
  }
}

if (fails.length) {
  console.error(`cardStats diverge do motor (${fails.length}):\n  ${fails.join("\n  ")}`);
  process.exit(1);
}
console.log(`ok: ${fx.cases.length} cartas batem com o motor`);
