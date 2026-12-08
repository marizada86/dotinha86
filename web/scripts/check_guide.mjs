// Confere o Guia (PLAN-DOTA86-010 §3.4, SPEC-DOTA86-011 G0): toda marca do catálogo existe no código, todo alvo
// dos roteiros está no catálogo, todo texto cabe no balão. Uso: npm run test:guide
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { ANCHORS, PENDING_ANCHORS } from "../src/guide/anchors.js";
import { CHAPTERS, DEMO_TASK } from "../src/guide/tasks.js";
import { SECTION_TABS } from "../src/sections.js";

const SRC = fileURLToPath(new URL("../src/", import.meta.url));
const MAX_TEXT = 160;
const fails = [];

const files = (dir) => readdirSync(dir).flatMap((f) => {
  const p = join(dir, f);
  return statSync(p).isDirectory() ? files(p) : p.endsWith(".jsx") ? [p] : [];
});
const code = files(SRC).map((p) => readFileSync(p, "utf8")).join("\n");

// marcas estáticas: data-guide="x", guide="x" (Abas) e guide: "x" (ação do Estado vazio)
const found = new Set();
for (const m of code.matchAll(/(?:data-guide|guide)(?:=|"?:\s*)"([a-z0-9.-]+)"/g)) found.add(m[1]);
// dinâmicas: nav.<id> para cada item do menu em main.jsx
const nav = readFileSync(join(SRC, "main.jsx"), "utf8");
if (nav.includes("data-guide={`nav.${id}`}")) {
  const menu = nav.slice(nav.indexOf("const NAV = ["), nav.indexOf("const TAB_PAGES"));
  for (const m of menu.matchAll(/\["([a-z]+)", "[^"]+", [A-Z]\w+/g)) found.add(`nav.${m[1]}`);
}
// aba.<rota> de cada aba das seções (sections.js)
if (nav.includes("data-guide={`aba.${t.route}`}")) {
  for (const tabs of Object.values(SECTION_TABS)) for (const [route] of tabs) found.add(`aba.${route}`);
}

// abas: <Tabs guide="x"> marca cada aba como x.<id>; os ids conferidos aqui são os das constantes das páginas
const TAB_IDS = {
  "colecao.tabs": ["all", "hero", "pro", "item", "team", "sets"],
  "combate.tabs": ["forja", "fusao", "reparo", "bancada"],
};
const tabGuides = new Set([...code.matchAll(/<Tabs[^>]*guide="([a-z0-9.-]+)"/g)].map((m) => m[1]));
for (const [g, list] of Object.entries(TAB_IDS)) {
  if (tabGuides.has(g)) for (const id of list) found.add(`${g}.${id}`);
  else fails.push(`abas sem a prop guide: ${g}`);
}
const combat = readFileSync(join(SRC, "pages/CombatShop.jsx"), "utf8");
if (!combat.includes(`const TABS = ${JSON.stringify(TAB_IDS["combate.tabs"]).replaceAll(",", ", ")};`)) {
  fails.push("as abas da Oficina mudaram: atualize TAB_IDS em check_guide.mjs");
}

for (const a of Object.keys(ANCHORS)) {
  if (!found.has(a)) fails.push(`marca sem elemento no código: ${a}`);
}
for (const a of PENDING_ANCHORS) {
  if (ANCHORS[a]) fails.push(`marca pendente também está no catálogo: ${a}`);
}

const ids = new Set();
for (const ch of CHAPTERS) {
  for (const t of ch.tasks) {
    if (ids.has(t.id)) fails.push(`tarefa repetida: ${t.id}`);
    ids.add(t.id);
    if (typeof t.done !== "function") fails.push(`${t.id}: falta done(progress)`);
    if (!t.title || !t.why) fails.push(`${t.id}: falta título ou porquê`);
  }
}
// os ids e a ordem das tarefas são os mesmos do servidor (api/game/guide.py, que calcula o "Feita")
const server = readFileSync(fileURLToPath(new URL("../../api/game/guide.py", import.meta.url)), "utf8");
const block = server.slice(server.indexOf("CHAPTERS = ["), server.indexOf("TASK_IDS ="));
const serverChapters = [...block.matchAll(/\("([a-z0-9-]+)", \[([^\]]*)\]\)/g)]
  .map((m) => [m[1], [...m[2].matchAll(/"([a-z0-9-]+)"/g)].map((x) => x[1])]);
const clientChapters = CHAPTERS.map((c) => [c.id, c.tasks.map((t) => t.id)]);
if (JSON.stringify(serverChapters) !== JSON.stringify(clientChapters)) {
  fails.push(`capítulos e tarefas diferentes do servidor: ${JSON.stringify(serverChapters)} × ${JSON.stringify(clientChapters)}`);
}

for (const t of [...CHAPTERS.flatMap((c) => c.tasks), DEMO_TASK]) {
  if (!t.steps?.length) fails.push(`${t.id}: sem passos`);
  t.steps.forEach((s, i) => {
    const where = `${t.id} passo ${i + 1}`;
    if (s.target && !ANCHORS[s.target]) fails.push(`${where}: alvo fora do catálogo: ${s.target}`);
    if (!s.text) fails.push(`${where}: sem texto`);
    else if (s.text.length > MAX_TEXT) fails.push(`${where}: texto com ${s.text.length} caracteres (máx. ${MAX_TEXT})`);
    if (s.fights?.text?.length > MAX_TEXT) fails.push(`${where}: texto da partida por lutas com ${s.fights.text.length} caracteres`);
    const ok = s.advance === "next" || s.advance?.click === true || typeof s.advance?.route === "string";
    if (!ok) fails.push(`${where}: advance inválido`);
    if (s.advance?.click && !s.target) fails.push(`${where}: passo de clique sem alvo`);
  });
}

const steps = CHAPTERS.flatMap((c) => c.tasks).reduce((n, t) => n + t.steps.length, 0);
if (fails.length) {
  console.error(fails.map((f) => `FALHA ${f}`).join("\n"));
  process.exit(1);
}
console.log(`ok: ${Object.keys(ANCHORS).length} marcas no código, ${ids.size} tarefa(s), ${steps} passos (+ demo), ${PENDING_ANCHORS.length} marcas pendentes`);
