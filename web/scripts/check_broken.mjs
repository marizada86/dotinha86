// Item quebrado (PLAN-DOTA86-063 Lote B): prazo mostrado nas telas. Uso: npm run test:broken
import { brokenDeadline, brokenLeftMs, formatLeft, isBroken } from "../src/brokenItem.js";
import { repairOrder } from "../src/pages/workshop/plan.js";

const fails = [];
const check = (where, cond, extra = "") => { if (!cond) fails.push(`${where} ${extra}`); };
const now = Date.parse("2026-12-06T12:00:00Z");
const at = (ms) => new Date(now + ms).toISOString();
const H = 3600e3, M = 60e3;

check("formato horas e minutos", formatLeft(14 * H + 22 * M) === "14 h 22 min", formatLeft(14 * H + 22 * M));
check("hora cheia sem minutos", formatLeft(2 * H) === "2 h");
check("só minutos", formatLeft(42 * M) === "42 min");
check("arredonda para cima", formatLeft(41 * M + 1) === "42 min");
check("menos de um minuto", formatLeft(10e3) === "menos de 1 min" && formatLeft(0) === "menos de 1 min");

const broken = { kind: "item", durability: 0, broken_until: at(5 * H) };
check("isBroken", isBroken(broken) && !isBroken({ ...broken, durability: 1 }) && !isBroken({ kind: "hero", durability: 0 }) && !isBroken(null));
check("tempo que falta", brokenLeftMs(broken, now) === 5 * H);
check("passou do prazo não fica negativo", brokenLeftMs({ ...broken, broken_until: at(-H) }, now) === 0);
check("sem prazo do servidor", brokenLeftMs({ kind: "item", durability: 0 }, now) === null && brokenDeadline({ kind: "item", durability: 0 }, now) === "");
check("prazo inválido", brokenLeftMs({ ...broken, broken_until: "x" }, now) === null);
check("item bom não tem prazo", brokenDeadline({ kind: "item", durability: 2, broken_until: at(H) }, now) === "");
check("texto do prazo", brokenDeadline(broken, now) === "some em 5 h");

// Oficina: o que some antes vem primeiro, depois os de deck e os mais gastos
const worn = [
  { id: 1, kind: "item", durability: 1, durability_max: 4, in_deck: true },
  { id: 2, kind: "item", durability: 0, durability_max: 4, in_deck: false, broken_until: at(8 * H) },
  { id: 3, kind: "item", durability: 0, durability_max: 4, in_deck: false, broken_until: at(2 * H) },
  { id: 4, kind: "item", durability: 2, durability_max: 6, in_deck: false },
];
check("ordem da Oficina", repairOrder(worn).map((c) => c.id).join() === "3,2,1,4", repairOrder(worn).map((c) => c.id).join());

if (fails.length) { console.error(fails.map((f) => `✗ ${f}`).join("\n")); process.exit(1); }
console.log("ok: item quebrado (prazo, formato e ordem da Oficina)");
