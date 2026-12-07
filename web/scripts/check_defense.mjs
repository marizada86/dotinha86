// Confere o aviso de cartas na defesa (web/src/defense.js, PLAN-DOTA86-067 Lote B). Uso: npm run test:defense
import { attackDecks, defenseCards, defenseWarning } from "../src/defense.js";

const fails = [];
const check = (where, cond, extra = "") => { if (!cond) fails.push(`${where} ${extra}`); };
const cat = { item: { branch: { name: "Iron Branch" } }, hero: { axe: { name: "Axe" } }, pro: {}, team: { og: { name: "OG" } } };
const card = (id, kind, card_id, in_defense) => ({ id, kind, card_id, in_defense });
const cards = [card(1, "team", "og", true), card(2, "hero", "axe", true), card(3, "item", "branch", true), card(4, "item", "branch", false),
  card(5, "pro", "x", true), card(6, "item", "branch", true)];
const deck = (over = {}) => ({ team_card: null, slots: [{ position: 1, pro: null, hero: null, starting: [], mid_items: [], items: [], ...over }] });

check("deck livre não avisa", defenseWarning(cat, deck({ items: [4] }), cards) === "");
check("outra cópia fica livre", defenseCards(deck({ items: [4] }), cards).length === 0);
check("acha em cada fila e posição", defenseCards(deck({ hero: 2, starting: [3], mid_items: [6], items: [4] }), cards).map((c) => c.id).join() === "2,3,6");
check("acha o time e o pro", defenseCards({ ...deck({ pro: 5 }), team_card: 1 }, cards).map((c) => c.id).join() === "1,5");
const text = defenseWarning(cat, { ...deck({ hero: 2, starting: [3], pro: 5 }), team_card: 1 }, cards);
check("três nomes e o resto contado", text.includes("OG, Axe, Iron Branch e mais 1"), text);
check("carta sem catálogo usa o id", defenseWarning(cat, deck({ pro: 5 }), cards).includes(": x."));
check("sem coleção não avisa", defenseWarning(cat, deck(), null) === "" && defenseCards(null, cards).length === 0);

check("deck da defesa não é opção de ataque", attackDecks([{ id: 1, defending: true }, { id: 2, defending: false }, { id: 3 }]).map((d) => d.id).join() === "2,3");
check("sem lista", attackDecks(null).length === 0);

if (fails.length) { console.error(fails.map((l) => `✗ ${l}`).join("\n")); process.exit(1); }
console.log("ok: cartas na defesa (filas, posições, cópia livre e aviso)");
