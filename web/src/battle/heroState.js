// PLAN-DOTA86-077: estado por herói derivado do replay (sequências de abates, multi-abates, variações de ouro, linha do
// tempo e gráfico de vantagem). Nada aqui pede dado novo do motor, exceto `farm.cash`, que é opcional.
const SIDES = ["A", "B"];
const other = (s) => (s === "A" ? "B" : "A");

export const creepLabel = (state) => (state === "mega" ? "mega" : state === "super" ? "super" : "normal");

export const slotVar = (pos) => `var(--slot-${pos})`;

// Escalonamento do Dota (3 a 10 abates seguidos; 2 a 5 no mesmo confronto), com nomes próprios em português.
export const STREAK_NAME = { 3: "Sequência", 4: "Dominando", 5: "Mega sequência", 6: "Imparável", 7: "Implacável", 8: "Monstruoso", 9: "Divino", 10: "Lendário" };
export const MULTI_NAME = { 2: "Duplo abate", 3: "Triplo abate", 4: "Ultra abate", 5: "Massacre" };
export const streakName = (n) => (n < 3 ? null : STREAK_NAME[Math.min(n, 10)]);
export const multiName = (n) => (n < 2 ? null : MULTI_NAME[Math.min(n, 5)]);

/** Percorre os confrontos em ordem. `parts` = [{ f, kills, shots }]. Devolve a sequência de cada herói ao fim e um registro por abate. */
export function walk(parts) {
  const streak = {};
  const records = [];
  parts.forEach((part, index) => {
    const multi = {};
    for (const k of part.kills) {
      const killer = k.killer ? `${k.side}${k.killer}` : null;
      const victim = `${other(k.side)}${k.victim}`;
      const ended = streak[victim] ?? 0;
      streak[victim] = 0;
      let now = 0, count = 0;
      if (killer) {
        now = streak[killer] = (streak[killer] ?? 0) + 1;
        count = multi[killer] = (multi[killer] ?? 0) + 1;
      }
      records.push({ part: index, t: part.f.t, seq: part.f.seq, side: k.side, killer, victim, killerPos: k.killer, victimPos: k.victim,
        ended, now, multi: count, first: Boolean(k.first), gold: k.gold ?? 0 });
    }
    for (const s of part.shots ?? []) streak[`${other(s.side)}${s.victim}`] = 0;     // o tiro da torre só zera a sequência
  });
  return { streak, records };
}

const whole = (f) => ({ f, kills: f.kills, shots: f.shots ?? [] });

/** Sequências na batida atual e os anúncios dos abates já mostrados nela. */
export function streaks(replay, beat, view) {
  const before = replay.events.slice(0, beat.before ?? 0).map(whole);
  const here = (view.fights ?? []).map((f) => ({
    f, kills: view.kills.filter((k) => k.seq === f.seq), shots: view.applied ? f.shots ?? [] : [] }));
  const { streak, records } = walk([...before, ...here]);
  const announce = [];
  for (const r of records.filter((x) => x.part >= before.length)) {
    if (r.first) announce.push({ kind: "first", side: r.side, pos: r.killerPos, text: "Primeiro abate" });
    if (r.ended >= 3) announce.push({ kind: "shutdown", side: r.side, pos: r.killerPos, text: `Sequência cortada (${r.ended})` });
    if (r.multi >= 2) announce.push({ kind: "multi", side: r.side, pos: r.killerPos, text: multiName(r.multi) });
    if (r.now >= 3) announce.push({ kind: "streak", side: r.side, pos: r.killerPos, text: streakName(r.now), n: r.now });
  }
  return { streak, announce };
}

/** Feed de abates de uma luta, para o log: cada abate e, logo abaixo dele, os anúncios que ele causou (primeiro abate,
 *  multi-abate, sequência e sequência cortada). `shown` limita aos abates já mostrados na tela (luta em andamento). */
export function fightFeed(replay, fight, shown = fight.kills) {
  const index = fight.seq - 1;
  const before = replay.events.slice(0, index).map(whole);
  const mine = shown.filter((k) => k.seq === undefined || k.seq === fight.seq);
  const { records } = walk([...before, { f: fight, kills: mine, shots: [] }]);
  const rows = [];
  for (const r of records.filter((x) => x.part === before.length)) {
    rows.push({ type: "kill", side: r.side, killerPos: r.killerPos, victimPos: r.victimPos, gold: r.gold });
    const say = (kind, text, n) => rows.push({ type: "say", kind, side: r.side, pos: r.killerPos, text, n });
    if (r.first) say("first", "Primeiro abate");
    if (r.multi >= 2) say("multi", multiName(r.multi));
    if (r.now >= 3) say("streak", streakName(r.now), r.now);
    if (r.ended >= 3) say("shutdown", `Sequência cortada (${r.ended})`);
  }
  return rows;
}

/** Maior sequência e maior multi-abate de cada herói na partida inteira. */
export function streakSummary(replay) {
  const best = {};
  // a sequência atravessa os confrontos, então percorremos tudo de uma vez
  const all = walk(replay.events.map(whole));
  for (const r of all.records) {
    if (!r.killer) continue;
    const b = best[r.killer] ?? (best[r.killer] = { streak: 0, multi: 0 });
    b.streak = Math.max(b.streak, r.now);
    b.multi = Math.max(b.multi, r.multi);
  }
  return best;
}

/** Variação de ouro de cada herói na batida: abate, assistência, morte, farm (resto) e compras. Só o que já aconteceu na tela. */
export function goldDeltas(replay, beat, view) {
  const out = {};
  const add = (key, kind, amount) => { if (Math.abs(amount) >= 1) (out[key] ??= []).push({ kind, amount: Math.round(amount) }); };
  if (beat.kind === "shop") {
    const spent = {};
    for (const b of replay.buys ?? []) if (b.after === beat.before) spent[`${b.side}${b.pos}`] = (spent[`${b.side}${b.pos}`] ?? 0) + b.cost;
    for (const [key, v] of Object.entries(spent)) add(key, "buy", -v);
    return out;
  }
  if (beat.kind !== "fight") return out;
  const kill = {}, assist = {}, lost = {};
  for (const k of view.kills) {
    if (k.killer) kill[`${k.side}${k.killer}`] = (kill[`${k.side}${k.killer}`] ?? 0) + k.gold;
    for (const p of k.assists ?? []) assist[`${k.side}${p}`] = (assist[`${k.side}${p}`] ?? 0) + (k.assist ?? 0);
    lost[`${other(k.side)}${k.victim}`] = (lost[`${other(k.side)}${k.victim}`] ?? 0) + (k.lost ?? 0);
  }
  for (const [key, v] of Object.entries(kill)) add(key, "kill", v);
  for (const [key, v] of Object.entries(assist)) add(key, "assist", v);
  for (const [key, v] of Object.entries(lost)) add(key, "death", -v);
  const prev = beat.before > 0 ? replay.events[beat.before - 1].farm : null;
  const last = view.fights[view.fights.length - 1];
  if (view.applied && prev && last.farm) {
    for (const side of SIDES) {
      last.farm.gold[side].forEach((g, i) => {
        const key = `${side}${i + 1}`;
        const farm = g - prev.gold[side][i] - (kill[key] ?? 0) - (assist[key] ?? 0) + (lost[key] ?? 0);
        add(key, "farm", farm);
      });
    }
  }
  return out;
}

/** Linha do tempo da partida: primeiro abate, sequências de 5 ou mais, multi-abates de 3 ou mais e estruturas caídas. */
export function timelineEvents(replay, name) {
  const out = [];
  const { records } = walk(replay.events.map(whole));
  const fell = replay.events.flatMap((f) => f.fell.map((x) => ({ ...x, t: f.t, seq: f.seq })));
  for (const r of records) {
    const who = name(r.side, r.killerPos);
    if (r.first) out.push({ t: r.t, side: r.side, text: `Primeiro abate: ${who}` });
    if (r.ended >= 5) out.push({ t: r.t, side: r.side, text: `${who} corta a sequência de ${r.ended} abates` });
    if (r.killer && r.now === 5) out.push({ t: r.t, side: r.side, text: `${who}: ${streakName(5)}` });
    if (r.killer && (r.now === 7 || r.now === 10)) out.push({ t: r.t, side: r.side, text: `${who}: ${streakName(r.now)}` });
    if (r.multi >= 3) out.push({ t: r.t, side: r.side, text: `${who}: ${multiName(r.multi)}` });
  }
  for (const x of fell) {
    const mine = x.side === "A";
    const what = x.structure === "throne" ? "o trono" : /^A\d$/.test(x.structure) ? `a torre ${x.structure[1]} do ancient`
      : x.structure === "barracks" ? "uma barraca" : `a ${x.structure}`;
    out.push({ t: x.t, side: mine ? "B" : "A", text: `Caiu ${what} ${mine ? "sua" : "do adversário"}` });
  }
  return out.sort((a, b) => a.t - b.t);
}

/** Vantagem de ouro e de XP do seu time ao longo dos confrontos: [{ t, gold, xp }] (positivo = você na frente). */
export function advantageSeries(replay) {
  const sum = (a) => a.reduce((x, y) => x + y, 0);
  const rows = replay.events.filter((e) => e.farm).map((e) => ({
    t: e.t, gold: sum(e.farm.gold.A) - sum(e.farm.gold.B), xp: sum(e.farm.xp.A) - sum(e.farm.xp.B) }));
  return rows.length ? [{ t: 0, gold: 0, xp: 0 }, ...rows] : [];
}
