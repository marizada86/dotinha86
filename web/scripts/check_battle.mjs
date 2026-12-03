// Confere o roteiro da batalha ao vivo (SPEC-DOTA86-023, W3 e W4) em replays reais do motor.
// Uso: npm run test:battle   (amostras: python -B tools/battle_fixture.py)
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { MS, buildBeats, frame, hitStructure, isTeamfight, reviewBeat, totalMs, verdict } from "../src/battle/timeline.js";

const replays = JSON.parse(readFileSync(fileURLToPath(new URL("../../tests/fixtures/battle_sample.json", import.meta.url)), "utf8"));
const fails = [];
const check = (ok, msg) => { if (!ok) fails.push(msg); };
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const sorted = (s) => [...s].sort((a, b) => a - b);
let fights = 0;

replays.forEach((rp, n) => {
  const at = `amostra ${n + 1}`;
  const beats = buildBeats(rp);
  const ev = rp.events;
  fights += ev.length;
  check(rp.version === 2, `${at}: não é replay 2`);
  check(beats[0].kind === "intro" && beats[1].shop === "inicial" && beats.at(-1).kind === "end", `${at}: abertura ou fim fora de ordem`);
  check(same(beats.flatMap((b) => b.fights ?? []), ev.map((_, i) => i)), `${at}: cada confronto uma vez, em ordem`);
  const early = beats.filter((b) => b.early);
  check(early.length === 3 && early.every((b) => b.fights.length === 3 && b.ms >= MS.round), `${at}: early são 3 rodadas de 3 rotas`);
  for (const b of beats.filter((x) => x.kind === "fight" && !x.early)) {
    const f = ev[b.fights[0]];
    check(b.ms === Math.max(isTeamfight(f) ? MS.teamfight : MS.skirmish, MS.kill * (f.kills.length + 2)), `${at}: duração do confronto ${b.fights[0] + 1}`);
  }
  check(totalMs(beats) === beats.reduce((s, b) => s + b.ms, 0) && totalMs(beats) < 180000, `${at}: total fora do esperado`);

  for (const b of beats.filter((x) => x.kind === "fight")) {
    const where = `${at}, confronto ${b.fights[0] + 1}`;
    const before = b.before ? ev[b.before - 1] : null;
    const last = ev[b.fights.at(-1)];
    const start = frame(rp, b, 0);
    const end = frame(rp, b, 1);
    check(!start.applied && start.kills.length === 0, `${where}: começa sem abates nem push`);
    check(start.bar === (before?.bar ?? 0) && (!before || same(start.hp, before.hp)), `${where}: antes do push, o estado anterior`);
    check(end.applied && same(end.hp, last.hp) && end.bar === last.bar, `${where}: no fim, o estado do motor`);
    for (const side of ["A", "B"]) check(same(sorted(end.dead[side]), sorted(last.dead[side])), `${where}: mortos de ${side}`);
    check(end.kills.length === b.fights.reduce((s, i) => s + ev[i].kills.length, 0), `${where}: todos os abates`);
    for (const f of end.fights.filter((x) => x.push?.damage > 0)) {            // o anel marca a estrutura atingida
      const foe = f.push.side === "A" ? "B" : "A";
      const hit = hitStructure(end.start, end.hp, f.push);
      const lost = hit === "throne" ? end.start[foe].throne - end.hp[foe].throne
        : end.start[foe][f.push.lane][hit] - end.hp[foe][f.push.lane][hit];
      check(lost > 0, `${where}: estrutura marcada não perdeu vida`);
    }
    let count = 0;
    for (let p = 0; p <= 1.0001; p += 0.02) {
      const f = frame(rp, b, p);
      check(f.kills.length >= count, `${where}: abate some`);
      count = f.kills.length;
    }
    for (const f of start.fights) {
      for (const [side, key] of [["A", "a"], ["B", "b"]]) check(f[key].every((p) => !start.dead[side].has(p)), `${where}: morto lutando`);
    }
  }
  // PLAN-DOTA86-030: todo abate tem assassino na luta; a tabela bate com os abates e as mortes do outro time
  for (const f of ev) for (const k of f.kills) check((k.side === "A" ? f.a : f.b).includes(k.killer), `${at}: assassino fora da luta ${f.seq}`);
  for (const [side, foe] of [["A", "B"], ["B", "A"]]) {
    const sum = (s, key) => rp.stats[s].reduce((n, r) => n + r[key], 0);
    const kills = ev.reduce((n, f) => n + f.kills.filter((k) => k.side === side).length, 0);
    check(sum(side, "kills") === kills && sum(foe, "deaths") === kills, `${at}: abates de ${side} não batem`);
  }
  const done = frame(rp, beats.at(-1), 1);
  const loser = rp.winner === "A" ? "B" : "A";
  check(done.hp[loser].throne === 0 && done.bar === rp.bar, `${at}: trono do perdedor no chão ao fim`);
  check(same(frame(rp, reviewBeat(ev.length - 1), 1).hp, ev.at(-1).hp), `${at}: rever o último confronto`);
  check(verdict(ev.at(-1)).includes(loser === "A" ? "o seu trono" : "o trono do adversário"), `${at}: frase do trono: ${verdict(ev.at(-1))}`);
  for (const f of ev) check(!/undefined|NaN/.test(verdict(f)), `${at}: frase quebrada no confronto ${f.seq}`);
});

if (fails.length) {
  console.error([...new Set(fails)].map((f) => `FALHA ${f}`).join("\n"));
  process.exit(1);
}
console.log(`ok: ${replays.length} partidas, ${fights} confrontos; durações em 1×: ${replays.map((r) => `${Math.round(totalMs(buildBeats(r)) / 1000)} s`).join(", ")}`);
