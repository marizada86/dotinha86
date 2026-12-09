// Confere o Manual do jogo (web/src/guide/manual.js) contra os números do motor
// (tests/fixtures/manual_numbers.json, gerado por `python -B tools/manual_fixture.py`). SPEC-DOTA86-014 MN2–MN4 e MN6.
// Uso: npm run test:manual
import { readFileSync, readdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { GLOSSARY, HELP_PLACES, MARK, SECTIONS, TASK_SECTION, fill, glossaryFor, search, sectionText, sectionsFor, withExample } from "../src/guide/manual.js";
import { CHAPTERS } from "../src/guide/tasks.js";

const path = fileURLToPath(new URL("../../tests/fixtures/manual_numbers.json", import.meta.url));
const n = withExample(JSON.parse(readFileSync(path, "utf8")));
const fails = [];
const check = (where, cond, extra = "") => { if (!cond) fails.push(`${where} ${extra}`); };

// Algarismos permitidos fora de marcador: posições, formatos de luta, "1ª", "n+1" e o nome DOTA86.
const ALLOWED = [/posiç(?:ão|ões) [\d, e]+/g, /\b\dv\d\b/g, /\b5 posições\b/g, /1ª/g, /\bn\+1\b/g, /DOTA86/g];
// números que não vêm do motor: o servidor os acrescenta com o recurso ligado
const EXTRA = { founder_days: 90, posts_age_days: 3, posts_per_day: 2, posts_pending: 3, posts_hot_days: 30, posts_hold: 3, feed_days: 7, feed_proposal_hours: 24 };
const fights = { ...n, ...EXTRA, fights_on: 1, founder_on: 1, wheel_on: 1, sponsorship_on: 1, community_on: 1, posts_on: 1, feed_on: 1 };
const duels = { ...n, fights_on: 0 };
const diamantes = { ...fights, wheel_diamonds: 1 };
const novo = { ...fights, combat_v2_on: 1 };   // combate novo (PLAN-DOTA86-075): a seção entra só com a chave ligada
const texts = [duels, fights, diamantes, novo].flatMap((m) => [
  ...sectionsFor(m).flatMap((s) => sectionText(s).map((t) => [s.id, t])),
  ...glossaryFor(m).map(([term, sec, def]) => [`glossário:${term}`, `${term} ${def}`]),
]);
// SPEC-DOTA86-030: com a partida por lutas, o Manual não fala em duelo nem em barra
for (const s of sectionsFor(novo)) {
  for (const t of sectionText(s)) check(`lutas ${s.id}`, !/duelo|\bbarra\b|high ground/i.test(t), t.slice(0, 90));
}
for (const [term, , def] of glossaryFor(novo)) check(`lutas glossário ${term}`, !/duelo|\bbarra\b|high ground/i.test(`${term} ${def}`));

// MN2: todo marcador tem número; nenhum algarismo solto
let marks = 0;
for (const [where, t] of texts) {
  for (const m of t.matchAll(MARK)) {
    marks++;
    check(`${where}: marcador {${m[1]}}`, { ...EXTRA, ...n }[m[1]] != null, "sem número no motor");
  }
  let rest = t.replace(MARK, "");
  for (const re of ALLOWED) rest = rest.replace(re, "");
  const digits = rest.match(/\d+/g);
  check(`${where}: algarismo escrito à mão`, !digits, JSON.stringify(digits) + " em: " + t.slice(0, 80));
  check(`${where}: texto final sem "?"`, !fill(t, { ...EXTRA, ...n }).includes("{"), fill(t, n).slice(0, 80));
}

// MN3: as dez seções do plano (nove de conteúdo + glossário na tela) e glossário apontando para seção que existe
const ids = SECTIONS.map((s) => s.id);
for (const id of ["partida", "duelo", "cartas", "deck", "moedas", "oficina", "progressao", "arena", "dotaplus"]) {
  check(`seção ${id}`, ids.includes(id));
}
check("ids únicos", new Set(ids).size === ids.length);
for (const [term, sec] of GLOSSARY) check(`glossário ${term}`, ids.includes(sec), `→ ${sec}`);
check("glossário em ordem alfabética", GLOSSARY.map((g) => g[0]).join("|") === [...GLOSSARY.map((g) => g[0])].sort((a, b) => a.localeCompare(b, "pt-BR")).join("|"));

// SPEC-DOTA86-047: a seção da Roleta só aparece com ela ligada
check("Roleta desligada", !sectionsFor(duels).some((s) => s.id === "roleta"));
check("Roleta ligada", sectionsFor(fights).some((s) => s.id === "roleta"));
// PLAN-DOTA86-073: com a Roleta em Gemas, o prêmio do mês de Dotinha+ muda de texto (e só ele)
const roleta = (m) => sectionText(sectionsFor(m).find((s) => s.id === "roleta")).join(" ");
check("Roleta em mês de Dotinha+", roleta(fights).includes("Um mês de Dotinha+") && !roleta(fights).includes("Gemas"));
check("Roleta em Gemas", roleta(diamantes).includes("{wheel.diamonds} Gemas: {wheel.odds.vip|chance}.")
  && roleta(diamantes).includes("Gemas na Roleta") && !roleta(diamantes).includes("Um mês de Dotinha+")
  && !roleta(diamantes).includes("{wheel.vip_days}"));
// PLAN-DOTA86-073 L4: com a porta aberta, o Manual não vende nada em Marizetes
const tudo = (m) => sectionsFor(m).flatMap((s) => sectionText(s)).join(" ");
const soGemas = { ...fights, diamonds_only: 1 };
check("Porta fechada: segundo caminho em Marizete", tudo(fights).includes("um Marizete libera na hora"));
check("Porta aberta: sem venda em Marizetes", !/um Marizete libera|e Marizetes sempre|Quando a aba VIP da Loja está disponível, ela mostra/.test(tudo(soGemas)));
check("Porta aberta: textos novos", ["uma Gema libera na hora", "gastar Gemas sempre confirmam", "comprado com Gemas",
  "só para virar Gemas"].every((t) => tudo(soGemas).includes(t)));
check("Porta aberta: título", sectionsFor(soGemas).find((s) => s.id === "dotaplus").title === "Dotinha+");
// PLAN-DOTA86-075: a seção do combate novo só aparece com a chave ligada, logo depois de "A partida", e traz seus termos
check("Combate novo desligado", !sectionsFor(fights).some((s) => s.id === "combate-novo") && !glossaryFor(fights).some((g) => g[1] === "combate-novo"));
const ordem = sectionsFor(novo).map((s) => s.id);
check("Combate novo ligado, depois de A partida", ordem.indexOf("combate-novo") === ordem.indexOf("partida") + 1);
check("Combate novo: termos no glossário", ["Ancient", "Barraca", "High-ground", "Mega creeps", "Vantagem entre heróis"].every((t) => glossaryFor(novo).some((g) => g[0] === t && g[1] === "combate-novo")));
check("Combate novo: glossário em ordem", glossaryFor(novo).map((g) => g[0]).join("|") === [...glossaryFor(novo).map((g) => g[0])].sort((a, b) => a.localeCompare(b, "pt-BR")).join("|"));
check("Combate novo: busca acha a seção", search("barraca", novo).includes("combate-novo") && search("vantagem", novo).includes("combate-novo") && !search("barraca", fights).includes("combate-novo"));
// PLAN-DOTA86-064: a seção do Patrocínio só aparece com ele ligado
check("Patrocínio desligado", !sectionsFor(duels).some((s) => s.id === "patrocinio"));
check("Patrocínio ligado", sectionsFor(fights).some((s) => s.id === "patrocinio"));

// MN4: busca com e sem acento
for (const [q, want] of [["Forja", "oficina"], ["trono", "partida"], ["potencial", "cartas"], ["limite", "moedas"],
  ["fusao", "oficina"], ["tática", "deck"], ["tatica", "deck"], ["patente", "arena"], ["marizetes", "dotaplus"], ["etapa", "progressao"]]) {
  check(`busca "${q}"`, search(q, n).includes(want), JSON.stringify(search(q, n)));
}
check("busca vazia mostra tudo", search("", n).length === SECTIONS.length);
check("busca sem resultado", search("zzzz", n).length === 0);

// MN6: toda ligação aponta para uma seção que existe; todo "?" usado nas telas está declarado; tarefas do Guia
const secIds = new Set([...SECTIONS, ...sectionsFor(novo)].map((s) => s.id));   // inclui as seções de recurso ligado (Roleta, Patrocínio)
for (const [place, sec] of Object.entries(HELP_PLACES)) check(`"?" ${place}`, secIds.has(sec), `→ ${sec}`);
const taskIds = new Set(CHAPTERS.flatMap((c) => c.tasks.map((t) => t.id)));
for (const [task, sec] of Object.entries(TASK_SECTION)) {
  check(`Saiba mais ${task}`, secIds.has(sec), `→ ${sec}`);
  check(`Saiba mais ${task}: tarefa existe`, taskIds.has(task));
}
const pagesDir = fileURLToPath(new URL("../src/pages/", import.meta.url));
const used = readdirSync(pagesDir).filter((f) => f.endsWith(".jsx"))
  .flatMap((f) => [...readFileSync(pagesDir + f, "utf8").matchAll(/<HelpLink[^>]*place="([a-z-]+)"/g)].map((m) => [f, m[1]]));
for (const [f, place] of used) check(`"?" em ${f}`, place in HELP_PLACES, place);
check("um \"?\" por tela declarada", Object.keys(HELP_PLACES).every((pl) => used.some(([, x]) => x === pl)),
  Object.keys(HELP_PLACES).filter((pl) => !used.some(([, x]) => x === pl)).join(","));

// exemplo do duelo fecha a conta
check("exemplo do duelo", Math.abs(n["example.pw"] - n["example.raw"] * n.syn_signature * n["example.level_mult"] * n["tactic.balanced.mult.early"]) < 0.06);

// PLAN-DOTA86-078: a moeda premium se chama Gema no jogo (`diamond` segue só nos identificadores). Nenhum texto
// visível pode dizer Diamante: Manual em todas as combinações, telas (fora de comentários) e notas de atualização.
const semDiamante = (where, text) => check(`texto visível com "Diamante" em ${where}`, !/Diamant/.test(text));
for (const m of [duels, fights, diamantes, soGemas, novo]) semDiamante("Manual", tudo(m));
const srcRoot = fileURLToPath(new URL("../src/", import.meta.url));
const telas = (dir) => readdirSync(dir, { withFileTypes: true }).flatMap((e) => e.isDirectory() ? telas(`${dir}${e.name}/`)
  : /\.(jsx?|mjs)$/.test(e.name) ? [`${dir}${e.name}`] : []);
for (const file of telas(srcRoot)) {
  const code = readFileSync(file, "utf8").replace(/\/\*[\s\S]*?\*\//g, "").replace(/(^|[^:"'`])\/\/.*$/gm, "$1");
  semDiamante(file.slice(srcRoot.length), code);   // só "Diamant" com maiúscula: rotas e chaves (`pvp-diamantes`) ficam
}
semDiamante("notas de atualização", readFileSync(fileURLToPath(new URL("../../data/patch_notes.json", import.meta.url)), "utf8")
  .replace(/"feature": "\w+"/g, ""));

if (fails.length) {
  console.error(`FALHA (${fails.length}):\n` + fails.join("\n"));
  process.exit(1);
}
console.log(`ok: manual (${SECTIONS.length} seções, ${GLOSSARY.length} termos, ${marks} números do motor, busca, ${used.length} "?" nas telas, ${Object.keys(TASK_SECTION).length} "Saiba mais")`);
