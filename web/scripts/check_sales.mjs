// Sequência de compra e venda (SPEC-DOTA86-075-D): contas da tela, sandbox e mochila da batalha.
// Uso: npm run test:sales
import { addSale, droppedText, lacksRoom, pruneSales, removeSale, sellable, sellValue } from "../src/sales.js";
import { inventory } from "../src/battle/timeline.js";
import { fromSnapshot, toSnapshot } from "../src/sandbox.js";

const fails = [];
const check = (where, cond, extra = "") => { if (!cond) fails.push(`${where} ${extra}`); };
const same = (where, got, want) => check(where, JSON.stringify(got) === JSON.stringify(want), JSON.stringify(got));

const cat = { rules: { max_items: 6 }, item: {
  tango: { name: "Tango", tier: "initial", cost: 90 }, wand: { name: "Magic Wand", tier: "initial", cost: 461 },
  boot: { name: "Boots of Speed", tier: "initial", cost: 500 }, treads: { name: "Power Treads", tier: "complete", cost: 1400 },
  mkb: { name: "Monkey King Bar", tier: "complete", cost: 5000 },
} };

same("venda é metade para baixo", sellValue(cat.item.wand), 230);

const steps = [
  { item: "tango", inventory: ["tango"], expired: [], replaces: [] },
  { item: "wand", inventory: ["tango", "wand"], expired: [], replaces: [] },
  { item: "boot", inventory: ["tango", "wand", "boot"], expired: [], replaces: [] },
  { item: "treads", inventory: ["wand", "treads"], expired: ["tango"], replaces: ["boot"] },
  { item: "mkb", inventory: ["wand", "treads", "mkb"], expired: [], replaces: [] },
];
same("nada para vender no primeiro passo", sellable(cat, steps, 0), []);
same("não oferece o que acabou nem o que a evolução toma", sellable(cat, steps, 3), ["wand"]);
same("só iniciais", sellable(cat, steps, 4), ["wand"]);
same("não oferece o já marcado", sellable(cat, steps, 4, [["wand", "mkb"]]), []);

const slot = { position: 1, sales: [["wand", "mkb"]] };
same("marcar venda", addSale(slot, "boot", "mkb"), [["wand", "mkb"], ["boot", "mkb"]]);
same("tirar venda", removeSale(slot, "wand", "mkb"), []);

const slots = [slot, { position: 2, sales: [["tango", "mkb"]] }];
same("nada a tirar quando tudo vale", pruneSales(slots, { 1: { sales: [null] }, 2: { sales: [null] } }), null);
same("prévia atrasada não tira nada", pruneSales(slots, { 1: { sales: [] } }), null);
const cut = pruneSales(slots, { 1: { sales: [null] }, 2: { sales: ["o consumível já acabou aos 12 min"] } });
same("tira só a venda recusada", cut.slots.map((s) => s.sales), [[["wand", "mkb"]], []]);
check("o aviso diz o que saiu", droppedText(cat, cut.dropped).includes("venda de Tango na Pos 2"));
check("falta de espaço", lacksRoom({ steps: [{ problem: null }, { problem: "sem espaço" }] }) && !lacksRoom({ steps: [] }) && !lacksRoom(undefined));

// mochila da batalha: o consumível acaba antes das compras do mesmo momento; a venda tira o item
const replay = {
  heroes: { A: [{ pos: 1 }], B: [] },
  buys: [
    { after: 0, side: "A", pos: 1, item: "Tango", replaces: [] },
    { after: 0, side: "A", pos: 1, item: "Magic Wand", replaces: [] },
    { after: 4, side: "A", pos: 1, item: "Tango", replaces: [] },
    { after: 6, side: "A", pos: 1, item: "Monkey King Bar", replaces: [], sold: ["Magic Wand"] },
  ],
  expired: [{ after: 4, side: "A", pos: 1, item: "Tango" }],
};
const beats = [{ kind: "intro", before: 0 }, { kind: "shop", before: 0 }, { kind: "fight", before: 4 }, { kind: "end", before: 9 }];
same("na saída", inventory(replay, beats, 1).A1.items, ["Tango", "Magic Wand"]);
same("o primeiro Tango acaba e o novo fica", inventory(replay, beats, 2).A1.items, ["Magic Wand", "Tango"]);
same("o vendido sai", inventory(replay, beats, 3).A1.items, ["Tango", "Monkey King Bar"]);

// sandbox: as vendas vão e voltam no retrato; deck sem venda não ganha a chave
const snap = { v: 2, name: "s", tactic: "balanced", team: null, team_rarity: "common", slots: [1, 2, 3, 4, 5].map((pos) => ({
  pos, pro: `p${pos}`, pro_rarity: "common", level: 1, hero: `h${pos}`, hero_rarity: "common", starting: [["wand", "common", 3, 3]],
  items: [["mkb", "common", 3, 3]], ...(pos === 1 ? { sales: [["wand", "mkb"]] } : {}) })) };
const draft = fromSnapshot({ rules: {} }, snap);
const back = toSnapshot(draft.deck, draft.pool);
same("venda volta no retrato", back.slots[0].sales, [["wand", "mkb"]]);
check("sem venda, sem chave", back.slots.slice(1).every((s) => !("sales" in s)));

if (fails.length) { console.error(`${fails.length} falha(s):\n${fails.join("\n")}`); process.exit(1); }
console.log("sales: ok");
