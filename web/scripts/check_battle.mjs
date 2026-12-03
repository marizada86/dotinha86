// Confere o roteiro da batalha ao vivo (SPEC-DOTA86-023, W3 e W4) em replays reais do motor.
// Uso: npm run test:battle   (amostras: python -B tools/battle_fixture.py)
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { MS, buildBeats, frame, hitStructure, inventory, isTeamfight, outcome, pastEntries, reviewBeat, score, SHORT_MS, shortBeats, totalMs, verdict } from "../src/battle/timeline.js";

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
  const short = shortBeats(rp);                                                // versão curta (SPEC-DOTA86-045)
  check(totalMs(short) <= SHORT_MS && short.at(-1).kind === "end" && short[0].kind === "intro", `${at}: curta fora do tempo ou sem fim`);
  check(short.some((b) => b.fights?.includes(ev.length - 1)), `${at}: curta sem a luta final`);
  check(short.filter((b) => b.kind === "shop").length === beats.filter((b) => b.kind === "shop").length, `${at}: curta perdeu uma loja`);
  check(same(inventory(rp, short, short.length - 1), inventory(rp, beats, beats.length - 1)).valueOf(), `${at}: inventário da curta`);
  const done = frame(rp, beats.at(-1), 1);
  const loser = rp.winner === "A" ? "B" : "A";
  check(done.hp[loser].throne === 0 && done.bar === rp.bar, `${at}: trono do perdedor no chão ao fim`);
  check(same(frame(rp, reviewBeat(ev.length - 1), 1).hp, ev.at(-1).hp), `${at}: rever o último confronto`);
  check(verdict(ev.at(-1)).includes(loser === "A" ? "o seu trono" : "o trono do adversário"), `${at}: frase do trono: ${verdict(ev.at(-1))}`);
  for (const f of ev) check(!/undefined|NaN/.test(verdict(f)), `${at}: frase quebrada no confronto ${f.seq}`);
  for (const f of ev) {
    const o = outcome(f);
    check(o.side === (f.push?.side ?? null) && !/undefined|NaN/.test(o.title + o.detail), `${at}: resultado do confronto ${f.seq}`);
  }
  // fila do log: o que já acabou, o mais recente primeiro, com todas as compras
  const all = pastEntries(rp, beats, beats.length - 1);
  check(same(all.filter((e) => e.kind === "fight").map((e) => e.fight.seq), ev.map((f) => f.seq).reverse()), `${at}: fila sem todos os confrontos`);
  check(all.reduce((n, e) => n + (e.rows?.length ?? 0), 0) === rp.shops.filter((s) => s.bought.length).length, `${at}: fila sem todas as compras`);
  check(pastEntries(rp, beats, 0).length === 0, `${at}: fila começa vazia`);
  // itens em tempo real: começa vazio, só cresce e termina com tudo o que foi comprado, até 12 por herói
  const count = (i) => Object.values(inventory(rp, beats, i)).reduce((n, s) => n + s.items.length, 0);
  const end = score(rp, beats.at(-1), frame(rp, beats.at(-1), 1));
  for (const side of ["A", "B"]) for (const r of rp.stats[side]) check(end[`${side}${r.pos}`].k === r.kills && end[`${side}${r.pos}`].d === r.deaths, `${at}: frags de ${side}${r.pos} não batem com a tabela`);
  check(count(0) === 0 && beats.every((_, i) => i === 0 || count(i) >= count(i - 1)), `${at}: inventário encolhe`);
  check(count(beats.length - 1) === rp.shops.reduce((n, s) => n + s.bought.length, 0), `${at}: inventário final não bate`);
  check(Object.values(inventory(rp, beats, beats.length - 1)).every((s) => s.items.length <= 12), `${at}: mais de 12 itens num herói`);
});

if (fails.length) {
  console.error([...new Set(fails)].map((f) => `FALHA ${f}`).join("\n"));
  process.exit(1);
}
console.log(`ok: ${replays.length} partidas, ${fights} confrontos; durações em 1×: ${replays.map((r) => `${Math.round(totalMs(buildBeats(r)) / 1000)} s`).join(", ")}`);
