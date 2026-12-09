// Confere o roteiro da batalha ao vivo (SPEC-DOTA86-023, W3 e W4) em replays reais do motor.
// Uso: npm run test:battle   (amostras: python -B tools/battle_fixture.py)
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { AT, ANC, BASE, PATHS, PLATEAU, RACKS_AT, RAMP_AT, TREES, VIEW, fightSpot, inPolygon, onPlateau, point, ramp } from "../src/battle/mapGeometry.js";
import { advantageSeries, creepLabel, fightFeed, goldDeltas, multiName, slotVar, streakName, streakSummary, streaks, timelineEvents, walk } from "../src/battle/heroState.js";
import { MS, PHASE_NAME, farmFor, highlights, levels, buildBeats, frame, hitStructure, inventory, isTeamfight, outcome, pastEntries, reviewBeat, score, SHORT_MS, shortBeats, totalMs, verdict, winChance } from "../src/battle/timeline.js";

const load = (name) => JSON.parse(readFileSync(fileURLToPath(new URL(`../../tests/fixtures/${name}`, import.meta.url)), "utf8"));
const v2 = load("battle_sample_v2.json");                        // combate novo: quatro fases (SPEC-DOTA86-075-B)
const replays = [...load("battle_sample.json"), ...v2];
const PHASES = ["early", "mid", "late", "superlate"];
const fails = [];
const check = (ok, msg) => { if (!ok) fails.push(msg); };
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const sorted = (s) => [...s].sort((a, b) => a - b);
let fights = 0;

check(v2.every((rp) => rp.ended_phase === "superlate"), "amostras do combate novo sem super-late");
check(PHASES.every((p) => PHASE_NAME[p]), "fase sem nome na tela");

replays.forEach((rp, n) => {
  const at = `amostra ${n + 1}`;
  const beats = buildBeats(rp);
  const ev = rp.events;
  fights += ev.length;
  check(rp.version === 2, `${at}: não é replay 2`);
  check(beats[0].kind === "intro" && beats[1].shop === "inicial" && beats.at(-1).kind === "end", `${at}: abertura ou fim fora de ordem`);
  check(same(beats.flatMap((b) => b.fights ?? []), ev.map((_, i) => i)), `${at}: cada confronto uma vez, em ordem`);
  const early = beats.filter((b) => b.early);
  const rounds = v2.includes(rp) ? 4 : 3;
  check(early.length === rounds && early.every((b) => b.fights.length === 3 && b.ms >= MS.round), `${at}: early são ${rounds} rodadas de 3 rotas`);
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
        : /^a\d$/.test(hit) ? end.start[foe].ancient[hit[1]] - end.hp[foe].ancient[hit[1]]
        : hit === "barracks" ? end.start[foe].barracks[f.push.lane] - end.hp[foe].barracks[f.push.lane]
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
    const shot = ev.reduce((n, f) => n + (f.shots ?? []).filter((x) => x.side === side).length, 0);   // mortes pela torre
    check(sum(side, "kills") === kills && sum(foe, "deaths") === kills + shot, `${at}: abates de ${side} não batem`);
  }
  const short = shortBeats(rp);                                                // versão curta (SPEC-DOTA86-045)
  check(totalMs(short) <= SHORT_MS && short.at(-1).kind === "end" && short[0].kind === "intro", `${at}: curta fora do tempo ou sem fim`);
  check(short.some((b) => b.fights?.includes(ev.length - 1)), `${at}: curta sem a luta final`);
  check(short.filter((b) => b.kind === "shop").length === beats.filter((b) => b.kind === "shop").length, `${at}: curta perdeu uma loja`);
  check(same(inventory(rp, short, short.length - 1), inventory(rp, beats, beats.length - 1)).valueOf(), `${at}: inventário da curta`);
  // B-017: chance estimada de vitória, vinda do motor por confronto e por loja; só o fim é definitivo
  check(rp.win && rp.win.start === 50 && (rp.buys ? true : Object.keys(rp.win.shops).length >= 2), `${at}: sem a estimativa do motor`);
  check(ev.every((f) => typeof f.win === "number" && f.win >= 1 && f.win <= 99), `${at}: estimativa fora de 1 a 99`);
  for (const b of beats) {
    const where = `${at}, batida ${b.kind}`;
    const v = frame(rp, b, 1);
    const c = winChance(v.win);
    check(c && c.you + c.them === 100 && c.you >= 0 && c.them >= 0, `${where}: percentuais não somam 100`);
    if (b.kind === "end") check(v.final && c.you === (rp.winner === "A" ? 100 : 0), `${where}: o fim mostra o resultado`);
    else check(!v.final && c.you >= 1 && c.you <= 99, `${where}: antes do fim nada é definitivo`);
    if (b.kind === "intro") check(c.you === 50, `${where}: começa meio a meio`);
    if (b.kind === "fight") {
      const prev = b.before ? ev[b.before - 1] : null;
      const first = ev[b.fights[0]];
      const turned = !prev || PHASES.indexOf(first.phase) > PHASES.indexOf(prev.phase);
      const shopName = { early: "inicial", mid: "fim do early", late: "late" }[first.phase];
      const expected = (turned && shopName ? rp.win.shops[shopName] : null) ?? (prev ? prev.win : rp.win.start);   // a loja que acabou de abrir vale
      check(frame(rp, b, 0).win === expected, `${where}: antes do push vale a estimativa da loja ou do confronto anterior`);
    }
    if (b.kind === "fight") check(v.win === ev[b.fights.at(-1)].win, `${where}: depois do push vale a do confronto`);
    if (b.kind === "shop") check(v.win === (rp.win.shops[b.shop] ?? rp.win.start), `${where}: loja ${b.shop}`);
  }
  // a barra não volta atrás entre uma batida e a seguinte: o fim de uma é o começo da outra
  beats.slice(1).forEach((b, i) => {
    const before = frame(rp, beats[i], 1).win;
    const after = frame(rp, b, b.kind === "fight" ? 0 : 1).win;
    if (b.kind !== "intro" && b.kind !== "end") check(before === after || b.kind === "shop", `${at}: a barra mexe entre as batidas ${i} e ${i + 1} (${before} → ${after})`);
  });
  const old = { ...rp, win: undefined, events: ev.map(({ win, ...rest }) => rest) };     // replay de antes do B-017
  check(beats.every((b) => winChance(frame(old, b, 1).win) === null), `${at}: replay antigo sem estimativa deve avisar`);
  check(winChance(33.4)?.you === 33 && winChance(33.4)?.them === 67 && winChance(50.5)?.you + winChance(50.5)?.them === 100 && winChance(undefined) === null, `${at}: arredondamento`);
  // B-017: cinco inventários por lado em qualquer batida, também antes da primeira compra
  for (const i of [0, 1, Math.floor(beats.length / 2), beats.length - 1]) {
    const bag = inventory(rp, beats, i);
    for (const side of ["A", "B"]) check(rp.heroes[side].length === 5 && rp.heroes[side].every((h) => bag[`${side}${h.pos}`]), `${at}: inventário de ${side} incompleto na batida ${i}`);
  }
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
  if (rp.buys) {                                        // economia: compras na hora, níveis e destaques
    check(rp.shops.length === 0 && rp.buys.length > 0 && !beats.some((b) => b.kind === "shop" && b.shop !== "inicial"), `${at}: combate novo ainda com loja fixa`);
    const ranks = beats.map((b) => levels(rp, b));
    check(ranks.every((r) => Object.keys(r).length === 10), `${at}: nível faltando`);
    check(Object.keys(ranks[0]).every((k) => ranks.every((r, i) => i === 0 || r[k] >= ranks[i - 1][k])), `${at}: nível diminui`);
    const notes = ev.flatMap((f) => highlights(rp, f).map((x) => x.text));
    // o log da luta traz os abates e os anúncios (feed), e não repete nada disso nos destaques
    check(!notes.some((t) => t.startsWith("Primeiro abate") || t.startsWith("Fim da sequência")), `${at}: destaque repete o feed`);
    const feeds = ev.map((f) => fightFeed(rp, f));
    check(feeds.every((rows, i) => rows.filter((r) => r.type === "kill").length === ev[i].kills.length), `${at}: feed sem todos os abates`);
    check(feeds.every((rows) => rows.every((r, i) => r.type === "kill" || (i > 0 && rows[i - 1].type !== undefined))), `${at}: anúncio solto, sem abate acima`);
    check(feeds.some((rows) => rows.some((r) => r.type === "say" && r.kind === "first")), `${at}: feed sem primeiro abate`);
    const half = ev.find((f) => f.kills.length >= 2);
    if (half) check(fightFeed(rp, half, half.kills.slice(0, 1)).filter((r) => r.type === "kill").length === 1, `${at}: feed ao vivo passa dos abates mostrados`);
    check(rp.structures.barracks > 0 && notes.some((t) => /^(Super|Mega) creeps/.test(t)), `${at}: sem aviso de barraca`);
    check(ev.some((f) => f.waves) && ev.filter((f) => f.waves).every((f) => verdict(f).includes("creeps") && outcome(f).detail.includes("creeps")), `${at}: onda fora da frase`);
    check(rp.structures.ancient?.length === 2 && ev.every((f) => f.hp.A.ancient.length === 2), `${at}: torres do ancient fora do replay`);
    check(ev.some((f) => f.fx?.length) && notes.some((t) => /abate|escapa|foge|salva|ignora|leva|controle/.test(t)), `${at}: sem destaque de item`);
    check(ev.some((f) => f.high) && notes.some((t) => t.includes("high-ground")), `${at}: sem aviso de high-ground`);
    check(ev.flatMap((f) => f.fell).some((x) => /^A\d$/.test(x.structure)) && notes.every((t) => !/undefined|NaN/.test(t)), `${at}: sem queda de torre do ancient`);
    check(ev.every((f) => (f.shots ?? []).every((x) => (x.side === "A" ? f.b : f.a).includes(x.victim))), `${at}: tiro em quem não lutou`);
    // E3: farm na tela, vindo do replay; os last hits só sobem e o do fim bate com a tabela (dentro do farm depois da última luta)
    check(ev.every((f) => f.farm), `${at}: confronto sem farm`);
    const lastFarm = farmFor(rp, beats.at(-1), frame(rp, beats.at(-1), 1));
    check(lastFarm === ev.at(-1).farm && farmFor(rp, beats[0], frame(rp, beats[0], 0)) === null, `${at}: farm da batida errado`);
    for (const side of ["A", "B"]) for (let i = 0; i < 5; i++) {
      const series = beats.map((b) => farmFor(rp, b, frame(rp, b, 1))?.lh[side][i] ?? 0);
      check(series.every((v, j) => j === 0 || v >= series[j - 1]) && series.at(-1) <= rp.stats[side][i].lh, `${at}: last hits de ${side}${i + 1}`);
    }
    check(ev.some((f) => Object.values(f.farm.lanes).some((l) => l.A.creeps === "mega" || l.B.creeps === "mega")), `${at}: sem mega creeps no farm`);
    check(notes.some((t) => t.includes("nível 6")) && notes.every((t) => !/undefined|NaN/.test(t)), `${at}: destaques quebrados: ${notes[0]}`);
  } else {
    check(levels(rp, beats.at(-1)) === null && ev.every((f) => highlights(rp, f).length === 0), `${at}: replay antigo ganhou nível`);
  }
  check(pastEntries(rp, beats, 0).length === 0, `${at}: fila começa vazia`);
  // itens em tempo real: começa vazio, só cresce e termina com tudo o que foi comprado, até 12 por herói
  const count = (i) => Object.values(inventory(rp, beats, i)).reduce((n, s) => n + s.items.length, 0);
  const end = score(rp, beats.at(-1), frame(rp, beats.at(-1), 1));
  for (const side of ["A", "B"]) for (const r of rp.stats[side]) check(end[`${side}${r.pos}`].k === r.kills && end[`${side}${r.pos}`].d === r.deaths, `${at}: frags de ${side}${r.pos} não batem com a tabela`);
  const total = rp.buys ? rp.buys.reduce((n, b) => n + 1 - b.replaces.length - (b.sold?.length ?? 0), 0) - (rp.expired?.length ?? 0)
    : rp.shops.reduce((n, s) => n + s.bought.length, 0);
  check(count(0) === 0 && (rp.buys || beats.every((_, i) => i === 0 || count(i) >= count(i - 1))), `${at}: inventário encolhe`);
  check(count(beats.length - 1) === total, `${at}: inventário final não bate`);
  check(Object.values(inventory(rp, beats, beats.length - 1)).every((s) => s.items.length <= (rp.expired ? 6 : 12)), `${at}: itens demais num herói`);
});

// PLAN-DOTA86-076: geometria do mapa. Torre de trilha fora do platô, barraca/ancient/trono dentro, uma rampa por trilha e lado.
for (const side of ["A", "B"]) {
  for (const lane of Object.keys(PATHS)) {
    AT[side].forEach((s, i) => check(onPlateau(side, point(lane, s)) === (i === 2), `mapa: torre ${i + 1} ${side} ${lane} ${i === 2 ? "fora" : "dentro"} do platô (só a T3 fica no alto)`));
    check(onPlateau(side, point(lane, RACKS_AT[side])), `mapa: barraca ${side} ${lane} fora do platô`);
    const r = ramp(lane, side);
    const before = point(lane, RAMP_AT[side] + (side === "A" ? 0.03 : -0.03)), after = point(lane, RAMP_AT[side] + (side === "A" ? -0.03 : 0.03));
    check(!onPlateau(side, before) && onPlateau(side, after), `mapa: rampa ${side} ${lane} não separa o chão do platô`);
    check(r.x > 0 && r.x < VIEW && r.y > 0 && r.y < VIEW, `mapa: rampa ${side} ${lane} fora do viewBox`);
    const s2 = AT[side][1], s3 = AT[side][2], sr = RAMP_AT[side], sb = RACKS_AT[side];
    check(side === "A" ? s2 > sr && sr > s3 && s3 > sb : s2 < sr && sr < s3 && s3 < sb, `mapa: ordem T2, escada, T3, barraca em ${side} ${lane}`);
  }
  for (const p of [...ANC[side], BASE[side]]) check(onPlateau(side, p), `mapa: ancient ou trono ${side} fora do platô`);
  check(PLATEAU[side].every(([x, y]) => x >= 0 && x <= VIEW && y >= 0 && y <= VIEW), `mapa: platô ${side} fora do viewBox`);
}
check(PLATEAU.B.every(([x, y], i) => x === VIEW - PLATEAU.A[i][0] && y === VIEW - PLATEAU.A[i][1]), "mapa: platôs não são simétricos");
check(TREES.length > 50 && TREES.every((p) => !onPlateau("A", p) && !onPlateau("B", p)), "mapa: mata cai dentro do platô");
{
  const mid = point("mid", 0.5);
  const flat = fightSpot("mid", null, mid), up = fightSpot("top", "A", mid), upB = fightSpot("bot", "B", mid);
  check(!flat.ramp && flat.x === mid[0], "mapa: luta sem high-ground deveria ficar no meio");
  check(up.ramp && onPlateau("A", [up.x, up.y]) && onPlateau("A", [up.x + up.t[0] * -30, up.y + up.t[1] * -30]), "mapa: luta com high-ground de A fora do platô");
  check(upB.ramp && onPlateau("B", [upB.x, upB.y]), "mapa: luta com high-ground de B fora do platô");
  check(inPolygon([10, 10], [[0, 0], [20, 0], [20, 20], [0, 20]]), "mapa: inPolygon");
}

// PLAN-DOTA86-077: cor de slot, sequências, multi-abates, variações de ouro, linha do tempo e gráfico.
{
  const css = readFileSync(fileURLToPath(new URL("../src/styles.css", import.meta.url)), "utf8");
  const slots = [1, 2, 3, 4, 5].map((n) => css.match(new RegExp(`--slot-${n}: *(#[0-9a-fA-F]{6})`))?.[1]);
  check(slots.every(Boolean), "slot sem cor em styles.css");
  const lum = (hex) => {
    const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
  };
  const dist = (a, b) => Math.hypot(...[1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16) - parseInt(b.slice(i, i + 2), 16)));
  for (const hex of slots.filter(Boolean)) check((lum(hex) + 0.05) / (lum("#1c1f24") + 0.05) >= 4.5, `slot ${hex} sem contraste 4,5:1 no fundo`);
  for (let i = 0; i < 5; i++) for (let j = i + 1; j < 5; j++) if (slots[i] && slots[j]) check(dist(slots[i], slots[j]) > 100, `slots ${i + 1} e ${j + 1} parecidos demais`);
  check(slotVar(3) === "var(--slot-3)", "slotVar");
  check(streakName(2) === null && streakName(3) && streakName(10) === streakName(14) && multiName(1) === null && multiName(5) === multiName(7), "nomes de sequência e multi-abate");
  check(creepLabel("mega") === "mega" && creepLabel("super") === "super" && creepLabel("x") === "normal", "creepLabel");
  let ended3 = 0;
  for (const rp of v2) {
    const beats = buildBeats(rp);
    const { records } = walk(rp.events.map((f) => ({ f, kills: f.kills, shots: f.shots ?? [] })));
    const flat = rp.events.flatMap((f) => f.kills);
    check(records.length === flat.length, "walk perdeu abates");
    records.forEach((r, i) => {
      if (r.ended >= 3) ended3 += 1;
      check((flat[i].streak ?? 0) === (r.ended >= 3 ? r.ended : 0) || (flat[i].streak ?? 0) === r.ended, `sequência encerrada não bate com o motor (${r.ended} contra ${flat[i].streak})`);
      check(r.now === 0 || r.now >= 1, "sequência negativa");
    });
    const best = streakSummary(rp);
    check(Object.values(best).every((b) => b.streak >= 1 && b.multi >= 1), "resumo de sequências incompleto");
    const series = advantageSeries(rp);
    check(series.length === rp.events.length + 1 && series[0].gold === 0, "série de vantagem");
    check(timelineEvents(rp, (side, pos) => `${side}${pos}`).every((e, i, a) => i === 0 || a[i - 1].t <= e.t), "linha do tempo fora de ordem");
    // ouro: o que o cartão mostra bate com os abates do replay
    beats.forEach((beat, bi) => {
      if (beat.kind !== "fight") return;
      const view = frame(rp, beat, 1);
      const d = goldDeltas(rp, beat, view);
      const got = Object.values(d).flat().filter((x) => x.kind === "kill").reduce((n, x) => n + x.amount, 0);
      const want = view.kills.reduce((n, k) => n + (k.killer ? k.gold : 0), 0);
      check(Math.abs(got - want) <= 5 * 3, `ouro de abate na batida ${bi}: ${got} contra ${want}`);
      check(Object.values(d).flat().every((x) => x.kind !== "death" || x.amount < 0), "perda de ouro positiva");
      const st = streaks(rp, beat, view);
      check(Object.values(st.streak).every((n) => n >= 0), "sequência atual negativa");
    });
    const end = score(rp, beats.at(-1), frame(rp, beats.at(-1), 1));
    for (const side of ["A", "B"]) for (const r of rp.stats[side]) check(end[`${side}${r.pos}`].a === r.assists, `assistências de ${side}${r.pos} não batem`);
    for (const e of rp.events) for (const side of ["A", "B"]) check(e.farm.cash[side].every((c, i) => c >= 0 && c <= e.farm.gold[side][i] + 1), "ouro em caixa maior que o patrimônio");
  }
  check(ended3 > 0, "nenhuma sequência encerrada nas amostras: o teste não cobre o Shutdown");
}

if (fails.length) {
  console.error([...new Set(fails)].map((f) => `FALHA ${f}`).join("\n"));
  process.exit(1);
}
console.log(`ok: ${replays.length} partidas, ${fights} confrontos; durações em 1×: ${replays.map((r) => `${Math.round(totalMs(buildBeats(r)) / 1000)} s`).join(", ")}`);
