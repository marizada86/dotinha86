// Confere as funções do console do playtester (web/src/trace.js) contra partidas reais do motor
// (tests/fixtures/trace_sample.json, gerado por `python tools/trace_fixture.py`). SPEC-DOTA86-012 PT3b, U5.
// Uso: npm run test:trace
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { TYPES, checkDuel, duelKey, filterEvents, heroesOf } from "../src/trace.js";

const path = fileURLToPath(new URL("../../tests/fixtures/trace_sample.json", import.meta.url));
const fx = JSON.parse(readFileSync(path, "utf8"));
const cat = { hero: Object.fromEntries(Object.entries(fx.heroes).map(([id, name]) => [id, { name }])) };
const fails = [];
const check = (where, cond, extra = "") => { if (!cond) fails.push(`${where} ${extra}`); };
const all = new Set(TYPES.map(([t]) => t));
let duels = 0;

fx.matches.forEach((m, i) => {
  const ev = m.trace;
  const tag = `partida ${i} (seed ${m.seed}, ${m.reason})`;
  // U5: a conta de todo duelo fecha (herói a herói e soma × rolagem)
  for (const e of ev.filter((x) => x.type === "duelo")) {
    duels++;
    const c = checkDuel(e.detail);
    check(`${tag} #${e.seq} conta`, c.ok, JSON.stringify({ A: c.sides.A, B: c.sides.B, pwA: e.detail.A.pw, pwB: e.detail.B.pw }));
    check(`${tag} #${e.seq} chave`, duelKey(e) === `${e.phase}:${e.detail.duel}`);
  }
  // sem rolagem: todas as rolagens valem 1
  if (m.seed === null) check(`${tag} sem rolagem`, ev.filter((x) => x.type === "duelo").every((e) => e.detail.A.roll === 1 && e.detail.B.roll === 1));
  // filtros
  check(`${tag} sem filtro`, filterEvents(ev, { types: all }, cat).length === ev.length);
  const onlyDuels = filterEvents(ev, { types: new Set(["duelo"]) }, cat);
  check(`${tag} só duelos`, onlyDuels.length > 0 && onlyDuels.every((e) => e.type === "duelo"));
  const mid = filterEvents(ev, { types: all, lane: "mid" }, cat);
  check(`${tag} lane mid`, mid.length > 0 && mid.every((e) => e.detail.duel === "mid"));
  for (const s of ["A", "B"]) {
    const side = filterEvents(ev, { types: new Set(["duelo"]), side: s }, cat);
    check(`${tag} lado ${s}`, side.every((e) => e.detail.winner === s));
  }
  const firstDuel = ev.find((e) => e.type === "duelo");
  const hero = heroesOf(firstDuel, cat).A[0];
  const byHero = filterEvents(ev, { types: all, q: hero.slice(0, 4).toUpperCase() }, cat);
  check(`${tag} busca "${hero}"`, byHero.includes(firstDuel) && byHero.every((e) => [...heroesOf(e, cat).A, ...heroesOf(e, cat).B].some((n) => n.toLowerCase().includes(hero.slice(0, 4).toLowerCase()))));
  check(`${tag} termina em resultado`, ev.at(-1).type === "resultado");
  if (m.reason === "throne") check(`${tag} trono`, ev.some((e) => e.type === "trono"));
});

if (fails.length) {
  console.error(fails.slice(0, 20).join("\n"));
  process.exit(1);
}
console.log(`ok: console (${fx.matches.length} partidas, ${duels} duelos com a conta fechada, filtros e busca)`);
