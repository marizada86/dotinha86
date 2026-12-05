// "Usar no deck" da Coleção (SPEC-DOTA86-039): a carta vai para a posição certa, sai de onde estava e respeita o limite.
import assert from "node:assert/strict";
import { candidates, emptySlots, placeCard } from "../src/deck.js";

const cat = { item: { boot: { tier: "initial" }, blade: { tier: "complete" } } };
const deck = { name: "d", slots: emptySlots(), team_card: null };
const at = (d, n) => d.slots.find((s) => s.position === n);

let d = placeCard(cat, deck, { id: 1, kind: "hero" }, 2).deck;
assert.equal(at(d, 2).hero, 1);
d = placeCard(cat, d, { id: 1, kind: "hero" }, 3).deck;                        // muda de posição, não duplica
assert.deepEqual([at(d, 2).hero, at(d, 3).hero], [null, 1]);
d = placeCard(cat, d, { id: 2, kind: "item", card_id: "boot" }, 3).deck;
d = placeCard(cat, d, { id: 3, kind: "item", card_id: "blade" }, 3).deck;
assert.deepEqual([at(d, 3).starting, at(d, 3).items], [[2], [3]]);
assert.ok(placeCard(cat, d, { id: 4, kind: "item", card_id: "blade" }, 3, 1).error);
assert.equal(placeCard(cat, d, { id: 9, kind: "team" }).deck.team_card, 9);
assert.equal(deck.slots[1].hero, null, "o deck de entrada não muda");

const buildCatalog = { rules: { starting_gold: 600, max_items: 1 }, item: {
  drum: { tier: "complete", build_lists: ["mid_items", "items"], category: "universal", cost: 1650, attrs: {} },
  late: { tier: "complete", build_lists: ["items"], category: "universal", cost: 4000, attrs: {} },
  boot: { tier: "initial", build_lists: ["starting", "mid_items"], category: "universal", cost: 450, attrs: {} },
}, hero: {} };
const buildCards = ["drum", "late", "boot"].map((card_id, i) => (
  { id: i + 20, kind: "item", card_id, rarity: "common", durability: 2, durability_max: 3 }
));
const offered = (queue) => candidates(buildCatalog, buildCards, deck, { kind: "item", queue, position: 1 }).map(({ card }) => card.card_id);
assert.deepEqual(offered("starting"), ["boot"]);
assert.deepEqual(offered("mid_items"), ["drum", "boot"]);
assert.deepEqual(offered("items"), ["late", "drum"]);
const withMid = placeCard(buildCatalog, deck, buildCards[0], 1, undefined, "mid_items").deck;
assert.deepEqual(at(withMid, 1).mid_items, [20]);
assert.ok(placeCard(buildCatalog, withMid, buildCards[2], 1).error);
assert.ok(placeCard(buildCatalog, deck, buildCards[1], 1, undefined, "mid_items").error);
console.log("ok: coleção (usar no deck)");
