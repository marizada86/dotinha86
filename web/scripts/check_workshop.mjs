// Confere as regras de tela da Oficina (web/src/pages/workshop/plan.js, PLAN-DOTA86-031 B-002). Uso: npm run test:workshop
import { canTrain, deckLabel, deckPlaces, levelFromXp, repairOrder, summary, xpToNext } from "../src/pages/workshop/plan.js";

import { trainedPairs, xpLine } from "../src/pages/workshop/fusionXp.js";

import { matchesFilter, partnerFor, rosterOrder } from "../src/pages/roster.js";

const fails = [];
const check = (where, cond, extra = "") => { if (!cond) fails.push(`${where} ${extra}`); };
const item = (id, durability, extra = {}) => ({ id, kind: "item", card_id: `i${id}`, rarity: "common", durability, durability_max: 4,
  in_deck: false, forged: false, ...extra });
const pro = (id, extra = {}) => ({ id, kind: "pro", card_id: `p${id}`, rarity: "rare", level: 3, xp: 200, in_deck: true,
  trained_today: 0, ...extra });

// decks vêm do editado por último: a carta em dois decks mostra o primeiro
const slot = (position, extra) => ({ position, pro: null, hero: null, starting: [], items: [], ...extra });
const cards = [item(1, 2), item(2, 4, { card_id: "i1" }), pro(3)];
const places = deckPlaces([
  { name: "Novo", team_card: 9, slots: [slot(5, { items: [1], pro: 3 })] },
  { name: "Velho", team_card: null, slots: [slot(1, { starting: [1] })] },
], cards);
check("deck editado por último", places.byCard.get(1).deck === "Novo" && places.byCard.get(1).pos === 5);
check("lugar por carta (outra cópia)", places.byKey.get("item:i1")?.pos === 5);
check("carta de time sem posição", deckLabel(places.byCard.get(9)) === "no deck");
check("selo com posição", deckLabel(places.byCard.get(3)) === "no deck · Pos 5");

const worn = [item(1, 0), item(2, 3, { in_deck: true }), item(3, 1, { in_deck: true }), item(4, 2)];
check("reparo: quebrado primeiro, depois deck e o mais gasto", repairOrder(worn).map((c) => c.id).join() === "1,3,2,4", repairOrder(worn).map((c) => c.id).join());

check("nível por XP", levelFromXp(149, 50, 20) === 2 && levelFromXp(150, 50, 20) === 3);
check("barra no meio do nível", JSON.stringify(xpToNext(pro(1), 50, 20)) === '{"have":50,"need":150}', JSON.stringify(xpToNext(pro(1), 50, 20)));
check("barra no nível máximo", xpToNext(pro(1, { level: 20 }), 50, 20) === null);
check("treina abaixo do teto e com limite", canTrain(pro(1), 15, 300, 5));
check("Comum não treina", !canTrain(pro(1, { rarity: "common" }), 15, 300, 5));
check("não conta no teto", !canTrain(pro(1, { level: 15 }), 15, 300, 5));
check("não conta sem limite do dia", !canTrain(pro(1, { trained_today: 260 }), 15, 300, 5));

const pair = [item(8, 4), item(9, 4)];
const base = { cards: [item(1, 4, { in_deck: true })], pairs: [], forge: { cap: 1, today: 0, items: [{ owned: true, forgeable: true }] },
  fragments: 100, fuseCost: () => 40, capOf: () => 15, daily: 300, perFragment: 5 };
const tab = (over) => summary({ ...base, ...over }).tab;
check("abre no Reparo com item de deck gasto", tab({ cards: [item(1, 2, { in_deck: true })], pairs: [pair] }) === "reparo");
check("item gasto fora de deck não puxa o Reparo", tab({ cards: [item(1, 2)], pairs: [pair] }) === "fusao");
check("fusão sem Fragmentos não puxa", tab({ pairs: [pair], fragments: 10 }) === "forja");
const used = { cap: 1, today: 1, items: base.forge.items };
check("o Treino saiu da Oficina (Elenco): não puxa aba", tab({ forge: used, cards: [pro(1)] }) === "forja");
check("nada a fazer: Forja", tab({ forge: used, cards: [] }) === "forja");

const s = summary({ ...base, cards: [item(1, 2, { in_deck: true }), item(2, 1), pro(3), pro(4, { in_deck: false }), pro(5, { level: 15 })], pairs: [pair] });
check("contadores só do que pede ação", s.forges === 1 && s.deckWorn === 1 && s.pairs === 1 && s.trainable === 1, JSON.stringify(s));
check("sem item forjável, a Forja não conta", summary({ ...base, forge: { cap: 1, today: 0, items: [] } }).forges === 0);

// aviso de XP na fusão (PLAN-DOTA86-066): só pro-player com XP
const trained = trainedPairs([[pro(1), pro(2, { xp: 50 })], [pro(3), pro(4, { xp: 0 })], [item(8, 4), item(9, 4)]]);
check("avisa só quando as duas cópias têm XP", trained.length === 1 && trained[0][0].id === 1, JSON.stringify(trained));
check("linha do XP", xpLine([pro(1, { xp: 50 }), pro(2)]) === "fica com 200 XP; perde 50 XP");

// Elenco (PLAN-DOTA86-066 B-006): com qual cópia fundir, filtros e ordem
const trio = [pro(11, { xp: 900 }), pro(12, { xp: 300 }), pro(13, { xp: 0 })];
check("funde com a cópia de menos XP", partnerFor(trio[0], [trio]).id === 13 && partnerFor(trio[2], [trio]).id === 12);
check("sem grupo, sem par", partnerFor(pro(99), [trio]) === null);
const can = (c) => c.rarity !== "common" && c.id === 12;
check("ordem: dá para treinar na frente", rosterOrder([pro(11, { rarity: "common" }), pro(12), pro(13)], can).map((c) => c.id).join() === "12,13,11");
check("filtro de fusão", matchesFilter(trio[1], "fuse", { trainable: can, groups: [trio] }) && !matchesFilter(pro(99), "fuse", { trainable: can, groups: [trio] }));

if (fails.length) {
  console.error(`FALHA (${fails.length}):\n` + fails.join("\n"));
  process.exit(1);
}
console.log("ok: oficina (decks, ordem, XP, contadores e aba de abertura)");
