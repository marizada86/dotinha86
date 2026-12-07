// Confere a chave de idempotência e a lista de "batalha não vista" (web/src/battle/unseen.js, PLAN-DOTA86-062 Lote D).
// Uso: npm run test:unseen
import { dismissMatch, dismissedIds, newNonce, onceKeeper, visibleUnseen } from "../src/battle/unseen.js";

const mem = new Map();
globalThis.localStorage = { getItem: (k) => mem.get(k) ?? null, setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) };
const fails = [];
const check = (where, cond, extra = "") => { if (!cond) fails.push(`${where} ${extra}`); };

// nonce: formato aceito pelo servidor (8 a 40 de letras, dígitos, "_" e "-")
const n = newNonce();
check("nonce no formato do servidor", /^[A-Za-z0-9_-]{8,40}$/.test(n), n);
check("nonces diferentes", newNonce() !== newNonce());

// onceKeeper: repete a chave só quando a resposta se perdeu (status 0) e o pedido é o mesmo
const k = onceKeeper();
const a = k.take("deck1:6");
check("mesmo pedido sem resposta repete a chave", (k.settle(Object.assign(new Error("rede"), { status: 0 })), k.take("deck1:6") === a));
check("outro pedido troca a chave", k.take("deck1:7") !== a);
const b = k.take("deck1:7");
k.settle();
check("sucesso encerra o pedido", k.take("deck1:7") !== b);
const c = k.take("x");
k.settle(Object.assign(new Error("recusa do jogo"), { status: 400 }));
check("recusa do jogo encerra o pedido", k.take("x") !== c);

// lista visível
const list = [{ id: 5 }, { id: 4 }, { id: 3 }];
check("lista inteira", visibleUnseen(list).length === 3);
check("dispensada some", visibleUnseen(list, { dismissed: [5] }).map((m) => m.id).join() === "4,3");
check("a travada some", visibleUnseen(list, { lockId: 4 }).map((m) => m.id).join() === "5,3");
check("a que está na janela some", visibleUnseen(list, { watching: (id) => id === 3 }).map((m) => m.id).join() === "5,4");
check("lista vazia ou nula", visibleUnseen(null).length === 0 && visibleUnseen([]).length === 0);

// dispensar é por conta
dismissMatch("1", 5);
check("dispensar guarda", dismissedIds("1").includes(5));
check("outra conta não herda", dismissedIds("2").length === 0);
dismissMatch("1", 6);
check("acumula para a mesma conta", dismissedIds("1").join() === "5,6");

if (fails.length) { console.error(fails.map((l) => `✗ ${l}`).join("\n")); process.exit(1); }
console.log("ok: batalha não vista (nonce, repetição só sem resposta, lista visível, dispensar por conta)");
