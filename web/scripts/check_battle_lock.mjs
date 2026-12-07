// Confere a trava depois de fechar uma batalha em andamento (web/src/battle/battleLock.js). Uso: npm run test:lock
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const memory = new Map();
globalThis.localStorage = { getItem: (k) => memory.get(k) ?? null, setItem: (k, v) => memory.set(k, String(v)), removeItem: (k) => memory.delete(k) };
const { clearLock, currentLock, formatWait, isWatching, matchPath, remainingMs, setLockPlayer, setWatching, startLock } = await import("../src/battle/battleLock.js");
const { SHORT_MS, buildBeats, playbackMs, shortBeats, totalMs } = await import("../src/battle/timeline.js");

const replays = JSON.parse(readFileSync(fileURLToPath(new URL("../../tests/fixtures/battle_sample.json", import.meta.url)), "utf8"));
const fails = [];
const check = (where, ok, extra = "") => { if (!ok) fails.push(`${where} ${extra}`); };

// ---- tempo do combate = o que a janela toca em 1×
for (const [n, rp] of replays.entries()) {
  const full = playbackMs(rp, false), short = playbackMs(rp, true);
  check(`amostra ${n + 1}: tempo cheio = soma das batidas`, full === totalMs(buildBeats(rp)) && full > 15000);
  check(`amostra ${n + 1}: versão curta cabe em ${SHORT_MS} ms`, short === totalMs(shortBeats(rp)) && short <= SHORT_MS && short < full, String(short));
}

// ---- trava
const T0 = 1_000_000;
check("sem conta, não trava", startLock({ id: 1, ms: 30000, now: T0 }) === null && currentLock() === null);
setLockPlayer(7);
check("caminho da partida normal e do duelo", matchPath(7) === "matches/7" && matchPath("duel:abc-1") === "pvp-diamonds/abc-1/battle");
check("sem tempo, não trava", startLock({ id: 1, ms: 0, now: T0 }) === null);
const duel = startLock({ id: "duel:abc", opponent: "Bruna", ms: 20000, now: T0 });
check("a batalha de um duelo também trava, por id de texto", duel?.id === "duel:abc" && currentLock()?.id === "duel:abc");
clearLock("duel:abc");
check("e a trava do duelo se libera pelo id", currentLock() === null);
const lock = startLock({ id: 1, opponent: "Pro Net", ms: 30000, now: T0 });
check("começa a trava", lock?.until === T0 + 30000 && currentLock()?.id === 1 && currentLock().opponent === "Pro Net");
check("a mesma partida não reinicia a contagem", startLock({ id: 1, ms: 99999, now: T0 + 5000 }).until === T0 + 30000);
check("falta o tempo que sobra", remainingMs(lock, T0 + 10000) === 20000 && remainingMs(lock, T0 + 30000) === 0 && remainingMs(lock, T0 + 99999) === 0);
check("a trava fica depois de acabar o tempo, até alguém ver o resultado", currentLock()?.id === 1);
check("liberar outra partida não solta esta", (clearLock(2), currentLock()?.id === 1));
setLockPlayer(8);
check("outra conta não é travada", currentLock() === null);
clearLock(1);
setLockPlayer(7);
check("outra conta não libera a trava alheia", currentLock()?.id === 1);
clearLock(1);
check("liberar pelo id", currentLock() === null);
startLock({ id: 3, ms: 1000, now: T0 });
clearLock();
check("liberar sem id", currentLock() === null);
memory.set("dota86.battle-lock", "{quebrado");
check("armazenamento corrompido não trava", currentLock() === null);

// ---- janela aberta
setWatching(5, true);
check("janela aberta", isWatching(5) && !isWatching(6));
setWatching(5, false);
check("janela fechada", !isWatching(5));

// ---- contador
check("contador", formatWait(23000) === "0:23" && formatWait(23001) === "0:24" && formatWait(65000) === "1:05" && formatWait(0) === "0:00" && formatWait(-5) === "0:00");

if (fails.length) {
  console.error(fails.map((line) => `✗ ${line}`).join("\n"));
  process.exit(1);
}
console.log(`ok: trava da batalha (${replays.length} replays, tempo cheio e curto, conta, janela e contador)`);
