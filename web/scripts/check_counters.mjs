// Vantagens entre heróis na preparação (PLAN-075 lote F): mesma conta do motor, só com o catálogo do combate novo.
import { counterEdge, counterMarks, counterRows } from "../src/counters.js";

let failed = 0;
const check = (ok, msg) => { if (!ok) { failed += 1; console.error(`FALHOU: ${msg}`); } };
const cat = { counters: { cap: 0.12, force: { light: 0.03, strong: 0.06 }, pairs: [
  { adv: "anti_mage", vs: "medusa", force: "strong", reason: "corta a mana" },
  { adv: "axe", vs: "anti_mage", force: "light", reason: "puxa" },
  { adv: "doom", vs: "axe", force: "strong", reason: "silencia" },
  { adv: "doom", vs: "medusa", force: "strong", reason: "silencia" },
  { adv: "puck", vs: "medusa", force: "strong", reason: "x" },
  { adv: "lion", vs: "medusa", force: "strong", reason: "y" },
] } };
const team = (...heroes) => heroes.map((hero, i) => ({ pos: i + 1, hero }));

const none = counterRows({}, team("axe"), team("medusa"));
check(none.length === 0, "sem catálogo novo não há vantagem");
const rows = counterRows(cat, team("anti_mage", "axe"), team("medusa", "anti_mage"));
check(rows.length === 2, `esperava 2 vantagens, veio ${rows.length}`);
const am = rows.find((r) => r.hero === "anti_mage" && r.vs === "medusa");
check(am?.side === "mine" && am.pos === 1 && am.vsPos === 1 && am.force === "strong" && am.reason === "corta a mana", "Anti-Mage contra Medusa");
const ax = rows.find((r) => r.hero === "axe");
check(ax?.side === "mine" && ax.pos === 2 && ax.vsPos === 2, "Axe contra Anti-Mage do adversário");

const e = counterEdge(cat, rows);
check(Math.abs(e.mine - 0.09) < 1e-9 && Math.abs(e.theirs + 0.09) < 1e-9, `ajuste ${JSON.stringify(e)}`);

// a soma de cada lado fica limitada a 12%, e o ajuste é a diferença entre os lados
const capped = counterRows(cat, team("doom", "puck", "lion"), team("medusa", "axe"));
check(Math.abs(counterEdge(cat, capped).mine - 0.12) < 1e-9, "teto de 12%");
const both = counterRows(cat, team("anti_mage", "doom"), team("medusa", "axe"));
check(Math.abs(counterEdge(cat, both).mine - 0.09) < 1e-9, `teto de um lado e vantagem do outro: ${counterEdge(cat, both).mine}`);   // 0,18 vira 0,12; menos 0,03 do Axe
check(Math.abs(counterEdge(cat, both).mine + counterEdge(cat, both).theirs) < 1e-9, "ajustes dos lados são opostos");

const marks = counterMarks(rows);
check(marks.mine[1].up === 1 && marks.theirs[1].down === 1 && marks.theirs[2].down === 1, "marcas por posição");
if (failed) process.exit(1);
console.log("ok: vantagens entre heróis (tabela, teto de 12%, lados opostos e marcas)");
