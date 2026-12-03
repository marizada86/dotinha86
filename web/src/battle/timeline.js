// Roteiro da batalha ao vivo (SPEC-DOTA86-023), sobre o replay versão 2 do motor. Sem React: dá para testar no Node
// (npm run test:battle). Nada é recalculado: vida das torres, mortos e barra vêm prontos de cada confronto.
export const MS = { intro: 4000, shop: 2000, round: 3000, break: 2500, skirmish: 1200, teamfight: 4000, end: 3000, kill: 800 };
export const LANE_NAME = { top: "rota de cima", mid: "meio", bot: "rota de baixo" };      // do seu ponto de vista
export const IN_LANE = { top: "na rota de cima", mid: "no meio", bot: "na rota de baixo" };
export const PHASE_NAME = { early: "Early", mid: "Mid", late: "Late" };
const SIDES = ["A", "B"];
const other = (s) => (s === "A" ? "B" : "A");

export const isTeamfight = (f) => Math.max(f.a.length, f.b.length) >= 4;
export const fmt = (x, d = 1) => Number(x).toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });

// cada abate fica pelo menos MS.kill na tela (PLAN-DOTA86-030): a batida tem um passo por abate e dois de folga
const atLeast = (base, events) => Math.max(base, MS.kill * (Math.max(...events.map((f) => f.kills.length)) + 2));

/** Batidas da partida, em ordem. `before` é quantos confrontos já aconteceram quando a batida começa. */
export function buildBeats(replay) {
  const ev = replay.events;
  const beats = [{ kind: "intro", ms: MS.intro, before: 0 }, { kind: "shop", shop: "inicial", ms: MS.shop, before: 0 }];
  let i = 0;
  while (i < ev.length && ev[i].phase === "early") {           // as três rotas de uma rodada acontecem juntas
    const fights = [];
    const t = ev[i].t;
    while (i < ev.length && ev[i].phase === "early" && ev[i].t === t) fights.push(i++);
    beats.push({ kind: "fight", fights, ms: atLeast(MS.round, fights.map((k) => ev[k])), before: fights[0], early: true });
  }
  beats.push({ kind: "shop", shop: "fim do early", ms: MS.break, before: i });
  let late = false;
  for (; i < ev.length; i++) {
    if (!late && ev[i].phase === "late") {
      late = true;
      beats.push({ kind: "shop", shop: "late", ms: MS.break, before: i });
    }
    beats.push({ kind: "fight", fights: [i], ms: atLeast(isTeamfight(ev[i]) ? MS.teamfight : MS.skirmish, [ev[i]]), before: i });
  }
  beats.push({ kind: "end", ms: MS.end, before: ev.length });
  return beats;
}

export const totalMs = (beats) => beats.reduce((n, b) => n + b.ms, 0);

/** Batida de um confronto só, já resolvido: usada para rever um confronto pela lista. */
export const reviewBeat = (index) => ({ kind: "fight", fights: [index], ms: 0, before: index });

export function fullHp(replay) {
  const side = () => ({ ...Object.fromEntries(replay.lanes.map((l) => [l, [...replay.structures.towers]])), throne: replay.structures.throne });
  return { A: side(), B: side() };
}

/** O que a tela mostra numa batida, com `progress` de 0 a 1: os abates aparecem um a um e só depois o push. */
export function frame(replay, beat, progress = 1) {
  const ev = replay.events;
  const prev = beat.before > 0 ? ev[beat.before - 1] : null;
  const out = {
    hp: prev ? prev.hp : fullHp(replay), bar: prev ? prev.bar : 0, dead: { A: new Set(), B: new Set() },
    fights: [], kills: [], latest: [], applied: true, phase: prev?.phase ?? "early", t: prev?.t ?? 0,
  };
  out.start = out.hp;           // vida ao começar a batida: onde a luta é desenhada e o que o push atingiu
  if (beat.kind === "shop") {
    const next = ev[beat.before];
    out.phase = beat.shop === "late" ? "late" : beat.shop === "fim do early" ? "mid" : "early";
    out.t = next ? next.t : out.t;
    return out;
  }
  if (beat.kind === "end") {
    const last = ev[ev.length - 1];
    out.hp = last.hp;
    out.bar = replay.bar;
    out.dead = { A: new Set(last.dead.A), B: new Set(last.dead.B) };
    out.phase = replay.ended_phase;
    out.t = replay.minutes;
    return out;
  }
  if (beat.kind !== "fight") return out;

  const fights = beat.fights.map((i) => ev[i]);
  const last = fights[fights.length - 1];
  const most = Math.max(...fights.map((f) => f.kills.length));
  const step = 1 / (most + 2);
  const shown = Math.max(0, Math.min(most, Math.floor(progress / step + 1e-9)));
  out.applied = progress >= step * (most + 1) - 1e-9;
  out.fights = fights;
  out.phase = last.phase;
  out.t = last.t;
  if (out.applied) { out.hp = last.hp; out.bar = last.bar; }
  for (const side of SIDES) {
    // mortos ao começar a batida (os que não caem nela) mais os abates já mostrados
    const dying = fights.flatMap((f) => f.kills.filter((k) => other(k.side) === side).map((k) => k.victim));
    out.dead[side] = new Set(last.dead[side].filter((p) => !dying.includes(p)));
  }
  for (const f of fights) {
    for (const k of f.kills.slice(0, shown)) {
      out.dead[other(k.side)].add(k.victim);
      out.kills.push({ ...k, seq: f.seq, lane: f.lane });
    }
    // o abate em destaque de cada luta: o último já mostrado
    const k = f.kills[Math.min(shown, f.kills.length) - 1];
    if (k) out.latest.push({ ...k, seq: f.seq, lane: f.lane });
  }
  return out;
}

/** Estrutura atingida por um push: a 1ª da trilha que perdeu vida ("throne" ou o índice 0 a 2 da torre). */
export function hitStructure(start, end, push) {
  const foe = other(push.side);
  const towers = start[foe][push.lane];
  const hit = towers.findIndex((v, i) => v > end[foe][push.lane][i]);
  if (hit >= 0) return hit;
  if (start[foe].throne > end[foe].throne) return "throne";
  const standing = towers.findIndex((v) => v > 0);          // sem dano: a primeira de pé
  return standing >= 0 ? standing : "throne";
}

export const heroName =(replay, side, pos) => replay.heroes[side].find((h) => h.pos === pos)?.hero ?? `posição ${pos}`;

const structureName = (f) => (f.structure === "throne"
  ? (f.side === "A" ? "o seu trono" : "o trono do adversário")
  : `${f.side === "A" ? "a sua" : "a"} ${f.structure}${f.side === "A" ? "" : " do adversário"}`);

/** Frase do resultado de um confronto, sempre do ponto de vista de quem joga (lado A). */
export function verdict(f) {
  if (!f.push) return "Mesmo número de vivos: ninguém avança.";
  const who = f.push.side === "A" ? "Você" : "O adversário";
  if (!f.push.damage) return `${who} fica com mais gente viva, mas não há estrutura ao alcance.`;
  let text = `${who} avança ${IN_LANE[f.push.lane]}: ${fmt(f.push.damage)} de dano`;
  if (f.push.ace) text += ", com o time inimigo inteiro morto";
  text += ".";
  if (f.fell.length) text += ` Caiu ${f.fell.map(structureName).join(", ")}.`;
  return text;
}

/** Itens comprados por você numa loja: [{ pos, hero, bought }]. */
export const myPurchases = (replay, shop) => replay.shops.filter((s) => s.side === "A" && s.shop === shop && s.bought.length);
