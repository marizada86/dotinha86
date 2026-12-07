import assert from "node:assert/strict";
import { initialOpening, openingTransition } from "../src/opening.js";
import { CHEST_TIMELINE, LIGHT_ATLAS } from "../src/ownArt.js";

const batches = [{ cards: [{ id: 1 }, { id: 2 }] }, { cards: [{ id: 3 }] }];
const act = (state, type, extra = {}) => openingTransition(state, { type, index: state.index, ...extra }, batches);
const reveal = (state, id) => act(state, "reveal", { id });

assert.equal(CHEST_TIMELINE.open, 5000);
assert.ok(CHEST_TIMELINE.ajar < CHEST_TIMELINE.lightStart);
assert.ok(CHEST_TIMELINE.lightStart + LIGHT_ATLAS.frames * 1000 / LIGHT_ATLAS.fps <= CHEST_TIMELINE.open);

const first = initialOpening(false);
assert.equal(first.stage, "opening");
assert.equal(reveal(first, 2), first);
const backs = act(first, "opened");
assert.equal(backs.stage, "cards");
assert.equal(backs.revealed.size, 0);
assert.equal(act(backs, "continue"), backs);

const one = reveal(backs, 2);
assert.deepEqual([...one.revealed], [2]);
assert.equal(reveal(one, 2), one);
assert.equal(reveal(one, 3), one);
assert.equal(act(one, "continue"), one);
const second = act(reveal(one, 1), "continue");
assert.equal(second.index, 1);
assert.equal(second.stage, "opening");
assert.equal(act(second, "opened", { index: 0 }), second);
assert.equal(act(act(second, "opened"), "continue").stage, "cards");
const summary = act(reveal(act(second, "opened"), 3), "continue");
assert.equal(summary.stage, "summary");
assert.deepEqual([...summary.revealed], [2, 1, 3]);
assert.equal(act(summary, "continue"), summary);

const all = act(one, "all");
assert.equal(all.stage, "all");
assert.deepEqual([...all.revealed], [2]);
assert.deepEqual([...reveal(all, 3).revealed], [2, 3]);
assert.equal(initialOpening(false, true).stage, "all");
assert.equal(initialOpening(true).stage, "cards");
const secondWithoutMotion = act(reveal(one, 1), "continue", { instant: true });
assert.equal(secondWithoutMotion.stage, "cards");
assert.equal(secondWithoutMotion.revealed.has(3), false);

// Virar todas (Melhoria do Baú): vira só o que a tela mostra, sem trocar de baú nem de etapa
assert.equal(act(first, "flip"), first);                                  // ainda animando: nada a virar
const flipped = act(one, "flip");
assert.deepEqual([...flipped.revealed].sort(), [1, 2]);                   // só o baú 0; a carta 3 é do baú 1
assert.equal(flipped.index, 0);
assert.equal(flipped.stage, "cards");
assert.equal(act(flipped, "flip"), flipped);                              // repetir não muda nada
assert.equal(act(backs, "flip", { index: 1 }), backs);                    // índice velho é ignorado
assert.equal(act(act(flipped, "continue"), "opened").index, 1);           // o baú seguinte segue fechado
assert.equal(act(act(flipped, "continue"), "opened").revealed.has(3), false);
assert.deepEqual([...act(all, "flip").revealed].sort(), [1, 2, 3]);       // em "Abrir todos" vale para o que aparece
assert.equal(act(summary, "flip"), summary);

console.log("ok: abertura (cinco segundos, revelação manual, fila e atalhos)");
