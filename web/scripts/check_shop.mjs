// Confere as lojas da preparação (web/src/shop.js, PLAN-DOTA86-060 B-018) com o catálogo real do motor.
// Uso: npm run test:shop   (o catálogo vem de tests/fixtures/shop_catalog.json, gerado por `python tools/shop_fixture.py`)
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { indexCatalog } from "../src/api.js";
import { buildPrices, buildProblems } from "../src/buildRules.js";
import { candidates, clearItems, placeCard, sellsIn, usedIds } from "../src/deck.js";
import { SHOP_INFO, SHOP_ORDER, bestCopy, copiesText, filterStock, shopStock } from "../src/shop.js";

const fx = JSON.parse(readFileSync(fileURLToPath(new URL("../../tests/fixtures/shop_catalog.json", import.meta.url)), "utf8"));
const cat = indexCatalog(fx.catalog);
const gold = cat.rules.starting_gold;
const fails = [];
const check = (where, cond, extra = "") => { if (!cond) fails.push(`${where} ${extra}`); };

// ---- elegibilidade: a mesma regra do motor (item_fits_build_list) e o custo do Início
const initial = cat.items.filter((item) => item.tier === "initial");
const complete = cat.items.filter((item) => item.tier === "complete");
const midComplete = complete.filter((item) => item.build_lists.includes("mid_items"));
const sold = (queue) => cat.items.filter((item) => sellsIn(item, queue, gold)).map((item) => item.id).sort().join();
const ids = (list) => list.map((item) => item.id).sort().join();
check("Início vende o inicial que cabe no ouro", sold("starting") === ids(initial.filter((item) => item.cost <= gold)), sold("starting"));
check("Mid vende o inicial e o completo liberado", sold("mid_items") === ids([...initial, ...midComplete]), sold("mid_items"));
check("Late vende só completos", sold("items") === ids(complete), sold("items"));
check("Início tem itens caros fora", initial.some((item) => item.cost > gold) && !sold("starting").includes("arcane_boots"));
check("um completo do Mid também vale no Late", midComplete.length > 0 && midComplete.every((item) => item.build_lists.includes("items")));

// o seletor antigo e a loja não discordam
const everyItem = (owner) => cat.items.map((item, index) => ({ id: owner + index, kind: "item", card_id: item.id, rarity: "common", durability: 3, durability_max: 3 }));
const bag = everyItem(1000);
const deck = { id: 1, name: "t", tactic: "balanced", team_card: null, slots: [1, 2, 3, 4, 5].map((position) => ({ position, pro: null, hero: null, starting: [], mid_items: [], items: [] })) };
for (const queue of SHOP_ORDER) {
  const fromPicker = candidates(cat, bag, deck, { kind: "item", queue, position: 1 }).map(({ card }) => cat.item[card.card_id].id).sort().join();
  const fromShop = shopStock(cat, bag, deck, { position: 1, queue }).entries.map((entry) => entry.id).sort().join();
  check(`seletor e loja iguais (${queue})`, fromPicker === fromShop);
  check(`estoque = regra (${queue})`, fromShop === sold(queue));
}

// ---- cartas de teste
const make = (id, itemId, extra = {}) => ({ id, kind: "item", card_id: itemId, rarity: "common", durability: 4, durability_max: 4, ...extra });
const boots = initial.find((item) => item.cost >= 500 && item.cost <= 600);
const branch = initial.find((item) => item.cost < 100);
const pricey = initial.find((item) => item.cost > gold);
const late = complete[0];
const base = [make(1, branch.id), make(2, branch.id, { durability: 2 }), make(3, boots.id), make(4, pricey.id), make(5, late.id), make(6, late.id, { reserved: true }),
  make(7, complete[1].id, { durability: 0 }), make(8, complete[2].id, { rarity: "legendary", durability: 6, durability_max: 6 })];
const stock = (queue, d = deck, cards = base, heroCard = null) => shopStock(cat, cards, d, { position: 1, queue, heroCard });
const entry = (s, id) => s.entries.find((e) => e.id === id);

let s = stock("starting");
check("Início só lista o que a coleção tem e cabe", s.entries.map((e) => e.id).sort().join() === [branch.id, boots.id].sort().join(), JSON.stringify(s.entries.map((e) => e.id)));
check("cópias agrupadas", entry(s, branch.id).copies === 2 && copiesText(entry(s, branch.id)) === "2 cópias" && copiesText(entry(s, boots.id)) === "1 cópia");
check("entrega a cópia menos gasta", entry(s, branch.id).card.id === 1);
check("mais barato primeiro no Início", s.entries[0].cost <= s.entries[1].cost);
check("ouro inicial livre", s.goldLeft === gold);
check("categorias só as que existem", s.categories.every(({ key }) => s.entries.some((e) => e.category === key)) && s.categories.length >= 1);
check("sem a fila cheia", !s.full && s.capacity === 6);

s = stock("mid_items");
check("Mid lista o inicial caro também", Boolean(entry(s, pricey.id)));
check("Mid sem completos fora da lista", !entry(s, late.id));

s = stock("items");
check("Late: copia reservada não conta", entry(s, late.id).copies === 1 && entry(s, late.id).card.id === 5);
const brokenEntry = entry(s, complete[1].id);
check("Late: só quebrado = indisponível com o prazo", !brokenEntry.available && brokenEntry.copies === 0 && brokenEntry.reason.startsWith("Quebrado: conserte na Oficina"), JSON.stringify(brokenEntry.reason));
const soon = new Date(Date.now() + 3 * 3600e3 + 59e3).toISOString();
const withDeadline = stock("items", deck, [make(40, complete[1].id, { durability: 0, broken_until: soon })]).entries[0];
check("Late: o prazo aparece", /some em 3 h/.test(withDeadline.reason), withDeadline.reason);
const mixed = stock("items", deck, [make(41, complete[1].id, { durability: 0 }), make(42, complete[1].id, { durability: 2 })]).entries[0];
check("Late: com cópia boa e quebrada entrega a boa", mixed.available && mixed.card.id === 42 && mixed.copies === 1);
check("seletor antigo não lista quebrado", !candidates(cat, [make(50, boots.id, { durability: 0 })], deck, { kind: "item", queue: "starting", position: 1 }).length);
const lowRarity = complete.find((item) => item.required_rarity !== "common");
const lowStock = lowRarity ? stock("items", deck, [make(20, lowRarity.id)]) : null;
check("Late: abaixo do potencial quando falta raridade", !lowRarity || lowStock.entries[0].tags.some((t) => t.text === "Abaixo do potencial"));
check("Late: raridade suficiente não avisa", !stock("items", deck, [make(21, lowRarity.id, { rarity: "legendary" })].slice(0, 1)).entries[0].tags.some((t) => t.text === "Abaixo do potencial"));
check("Late: raridade alta entrega a carta rara", entry(s, complete[2].id).card.id === 8);

// ---- item já no deck e item no Mercado
const placedDeck = { ...deck, slots: deck.slots.map((slot) => slot.position === 2 ? { ...slot, items: [5] } : slot) };
s = stock("items", placedDeck);
const placed = entry(s, late.id);
check("cópia no deck some do estoque livre", placed.copies === 0 && !placed.available && placed.reason === "Todas as cópias já estão no deck", JSON.stringify(placed));
const reservedOnly = stock("items", deck, [make(9, late.id, { reserved: true })]);
check("só no Mercado: indisponível", !reservedOnly.entries[0].available && reservedOnly.entries[0].reason.includes("Mercado"));
check("indisponível vai para o fim", (() => { const list = stock("items", placedDeck).entries; return list.findIndex((e) => !e.available) >= list.filter((e) => e.available).length; })());

// ---- ouro inicial e limite compartilhado
const spentDeck = { ...deck, slots: deck.slots.map((slot) => slot.position === 1 ? { ...slot, starting: [3] } : slot) };
s = stock("starting", spentDeck);
check("ouro inicial livre desconta a fila", s.goldLeft === gold - boots.cost, String(s.goldLeft));
const over = initial.find((item) => item.cost <= gold && item.cost > gold - boots.cost);
const overStock = over ? stock("starting", spentDeck, [...base, make(30, over.id)]) : null;
check("item que passa do ouro livre avisa", !over || overStock.entries.find((e) => e.id === over.id).tags.some((t) => t.text.startsWith("Passa do ouro")));
check("item que cabe não avisa", !entry(s, branch.id).tags.some((t) => t.text.startsWith("Passa do ouro")) || boots.cost + branch.cost > gold);
const costly = { ...deck, slots: deck.slots.map((slot) => slot.position === 1 ? { ...slot, starting: [3, 4, 5, 6, 7], mid_items: [8] } : slot) };
s = stock("mid_items", costly);
check("Início e Mid dividem o limite", s.capacity === cat.rules.max_items - 5 && s.used === 1 && s.full, `${s.capacity}/${s.used}`);
const sharedFull = { ...deck, slots: deck.slots.map((slot) => slot.position === 1 ? { ...slot, starting: [3, 4, 5, 6], mid_items: [7, 8] } : slot) };
check("Início e Mid cheios juntos", stock("mid_items", sharedFull).full && stock("starting", sharedFull).full && !stock("items", sharedFull).full);
const full = { ...deck, slots: deck.slots.map((slot) => slot.position === 1 ? { ...slot, items: [11, 12, 13, 14, 15, 16] } : slot) };
check("Late cheio", stock("items", full).full === true);

// ---- escolher põe no fim da fila certa e respeita o limite
const picked = placeCard(cat, deck, entry(stock("starting"), boots.id).card, 1, undefined, "starting");
check("escolher põe na fila de origem", picked.deck?.slots[0].starting.join() === "3" && picked.deck.slots[0].items.length === 0);
check("fila errada é recusada", Boolean(placeCard(cat, deck, entry(stock("items"), late.id).card, 1, undefined, "starting").error));

// ---- busca e categoria
const lateStock = stock("items");
check("busca pelo nome", filterStock(lateStock.entries, cat.item[late.id].name.slice(0, 4).toUpperCase(), null).some((e) => e.id === late.id));
check("busca sem resultado", filterStock(lateStock.entries, "zzzzzz", null).length === 0);
check("categoria filtra", filterStock(lateStock.entries, "", lateStock.entries[0].category).every((e) => e.category === lateStock.entries[0].category));

// ---- Limpar inventário: saem os itens só da posição escolhida; o resto fica
const packed = { ...deck, team_card: 99, slots: deck.slots.map((slot) => ({ ...slot, pro: 100 + slot.position, hero: 200 + slot.position,
  starting: [300 + slot.position], mid_items: [400 + slot.position], items: [500 + slot.position] })) };
const cleared = clearItems(packed, 2);
const empty = (slot) => !slot.starting.length && !slot.mid_items.length && !slot.items.length;
check("limpar: a posição escolhida fica sem itens", empty(cleared.slots[1]));
check("limpar: as outras posições mantêm os itens", cleared.slots.every((slot, i) => i === 1 || (slot.starting.length && slot.mid_items.length && slot.items.length)));
check("limpar: pro, herói, time e tática ficam", usedIds(cleared).size === 23 && cleared.slots.every((slot) => slot.pro && slot.hero) && cleared.tactic === packed.tactic && cleared.team_card === 99);
check("limpar: o deck de origem não muda", packed.slots.every((slot) => slot.items.length === 1));

// ---- melhor cópia
check("melhor cópia: funcionando antes de quebrada", bestCopy([make(1, "x", { durability: 0 }), make(2, "x", { durability: 1 })]).id === 2);
check("melhor cópia: vazia", bestCopy([]) === null);

// ---- textos das lojas
check("botões por fila", SHOP_INFO.starting.open === "Abrir Loja" && SHOP_INFO.mid_items.open === "Abrir Loja" && SHOP_INFO.items.open === "Abrir Loja Secreta");
check("nomes por fila", SHOP_INFO.starting.phase === "Início" && SHOP_INFO.mid_items.phase === "Mid" && SHOP_INFO.items.phase === "Late");

// ---- combate novo (SPEC-DOTA86-075-A): mesmas regras do motor e lojas por função
const v2 = JSON.parse(readFileSync(fileURLToPath(new URL("../../tests/fixtures/build_rules.json", import.meta.url)), "utf8"));
const cat2 = indexCatalog(v2.catalog);
for (const { position, items, problems, paid } of v2.cases) {
  const mine = buildProblems(cat2, position, items);
  check("motivo igual ao motor", JSON.stringify(mine) === JSON.stringify(problems), `pos ${position} ${items} → ${mine}`);
  check("preço igual ao motor", JSON.stringify(buildPrices(cat2, items, mine)) === JSON.stringify(paid), `pos ${position} ${items}`);
}
const own = (id, itemId) => make(id, itemId);
const bag2 = [own(1, "boots_of_speed"), own(2, "power_treads"), own(3, "phase_boots"), own(4, "butterfly"), own(5, "butterfly"),
  own(6, "glimmer_cape"), own(7, "battle_fury")];
const deck2 = (slot) => ({ ...deck, slots: deck.slots.map((s) => (s.position === 1 ? { ...s, ...slot } : s)) });
const look = (queue, slot = {}) => shopStock(cat2, bag2, deck2(slot), { position: 1, queue });
check("loja só mostra a função", !look("items").entries.some((e) => e.id === "glimmer_cape") && look("items").entries.some((e) => e.id === "butterfly"));
check("Mid vende completo", look("mid_items").entries.some((e) => e.id === "battle_fury"));
const second = look("items", { items: [4] }).entries.find((e) => e.id === "butterfly");
check("repetido fica bloqueado com o motivo", !second.available && second.reason.includes("item repetido"), second.reason);
const boot = look("mid_items", { mid_items: [2] }).entries.find((e) => e.id === "phase_boots");
check("segunda bota bloqueada", !boot.available && boot.reason.includes("segunda bota"), boot.reason);
const upgrade = look("mid_items", { starting: [1] }).entries.find((e) => e.id === "power_treads");
check("evolução mostra a diferença", upgrade.tags.some((t) => t.text.startsWith("Evolução: paga")), JSON.stringify(upgrade.tags));
check("seletor não oferece o que fere a regra",
  !candidates(cat2, bag2, deck2({ items: [4] }), { kind: "item", queue: "items", position: 1 }).some(({ card }) => card.card_id === "butterfly" || card.card_id === "glimmer_cape"));
check("usar no deck recusa fora da função", Boolean(placeCard(cat2, deck2({}), bag2[5], 1).error));
const byId2 = Object.fromEntries(bag2.map((c) => [c.id, c]));
check("usar no deck recusa repetido", Boolean(placeCard(cat2, deck2({ items: [4] }), bag2[4], 1, undefined, "items", byId2).error));

if (fails.length) {
  console.error(fails.map((line) => `✗ ${line}`).join("\n"));
  process.exit(1);
}
console.log(`ok: lojas (${SHOP_ORDER.length} filas, ${cat.items.length} itens do catálogo, regra igual à do motor)`);
