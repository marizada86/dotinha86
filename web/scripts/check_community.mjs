// Confere as contas da Comunidade (PLAN-DOTA86-068). Uso: npm run test:community
import assert from "node:assert/strict";
import { appendPosts, communityTab, emptyWallText, fitSize, likesText, shrinkSteps, pendingText, percent, splitNotices, votesText, when } from "../src/community.js";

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
// Mural (PLAN-DOTA86-071)
assert.equal(likesText(1), "1 curtida");
assert.equal(likesText(0), "0 curtidas");
assert.deepEqual(appendPosts([{ id: 1 }, { id: 2 }], [{ id: 2 }, { id: 3 }]).map((p) => p.id), [1, 2, 3]);
assert.equal(communityTab("#/comunidade"), "mural");
assert.equal(communityTab("#/comunidade?aba=equipe"), "equipe");
assert.equal(communityTab("#/avisos"), "equipe");
assert.match(emptyWallText("mine"), /Você/);
assert.match(emptyWallText("new"), /Ainda não há post/);
assert.deepEqual(fitSize(3200, 1800, 1600), { width: 1600, height: 900 });
assert.deepEqual(fitSize(800, 600, 1600), { width: 800, height: 600 });
assert.deepEqual(fitSize(4000, 1, 1600), { width: 1600, height: 1 });
assert.deepEqual(shrinkSteps(1600).map((s) => s.side), [1600, 1600, 1280, 1024, 800]);
console.log("community: ok");
