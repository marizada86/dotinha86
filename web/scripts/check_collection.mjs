// "Usar no deck" da Coleção (SPEC-DOTA86-039): a carta vai para a posição certa, sai de onde estava e respeita o limite.
import assert from "node:assert/strict";
import { emptySlots, placeCard } from "../src/deck.js";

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
console.log("ok: coleção (usar no deck)");
