// Confere as contas da Comunidade (PLAN-DOTA86-068). Uso: npm run test:community
import assert from "node:assert/strict";
import { pendingText, percent, splitNotices, votesText, when } from "../src/community.js";

assert.equal(percent(0, 0), 0);
assert.equal(percent(1, 3), 33);
assert.equal(votesText(1), "1 voto");
assert.equal(votesText(0), "0 votos");
assert.equal(pendingText(2), "Há 2 votações esperando o seu voto");
assert.equal(when("2026-12-08T02:30:00+00:00"), "07/12 às 23:30");

const history = [                                           // como o servidor manda: do mais novo ao mais antigo
  { id: 4, pinned: false, ended: false },
  { id: 3, pinned: true, ended: false },
  { id: 2, pinned: true, ended: true },
  { id: 1, pinned: true, ended: false },
];
const { pinned, others } = splitNotices(history);
assert.deepEqual(pinned.map((n) => n.id), [1, 3]);
assert.deepEqual(others.map((n) => n.id), [4, 2]);
console.log("community: ok");
