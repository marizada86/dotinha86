// Roteiro da batalha ao vivo (SPEC-DOTA86-023), sobre o replay versão 2 do motor. Sem React: dá para testar no Node
// (npm run test:battle). Nada é recalculado: vida das torres, mortos e barra vêm prontos de cada confronto.
export const MS = { intro: 1200, shop: 1000, round: 1300, break: 1400, skirmish: 700, teamfight: 1600, end: 1600, kill: 320 };   // média de ~35 s em 1×
export const LANE_NAME = { top: "rota de cima", mid: "meio", bot: "rota de baixo" };      // do seu ponto de vista
export const IN_LANE = { top: "na rota de cima", mid: "no meio", bot: "na rota de baixo" };
export const PHASE_NAME = { early: "Early", mid: "Mid", late: "Late", superlate: "Super-late" };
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
  // combate novo (replay com `buys`): a compra é na hora, só há a batida das compras da saída
  if (!replay.buys) beats.push({ kind: "shop", shop: "fim do early", ms: MS.break, before: i });
  let late = false;
  for (; i < ev.length; i++) {
    if (!replay.buys && !late && ev[i].phase === "late") {
      late = true;
      beats.push({ kind: "shop", shop: "late", ms: MS.break, before: i });
    }
    beats.push({ kind: "fight", fights: [i], ms: atLeast(isTeamfight(ev[i]) ? MS.teamfight : MS.skirmish, [ev[i]]), before: i });
  }
  beats.push({ kind: "end", ms: MS.end, before: ev.length });
  return beats;
}

export const totalMs = (beats) => beats.reduce((n, b) => n + b.ms, 0);

export const SHORT_MS = 15000;
/** Versão curta (etapa já vencida, SPEC-DOTA86-045): abertura, lojas, as últimas lutas grandes, a luta final e o fim,
 *  tudo em até SHORT_MS. As lojas ficam todas, para os inventários continuarem certos. */
export function shortBeats(replay) {
  const all = buildBeats(replay);
  const fights = all.filter((b) => b.kind === "fight");
  const big = fights.filter((b) => b.fights.some((i) => isTeamfight(replay.events[i]))).slice(-3);
  const keep = new Set([...big, ...fights.slice(big.length ? -1 : -3)]);
  const beats = all.filter((b) => b.kind !== "fight" || keep.has(b));
  const factor = Math.min(1, SHORT_MS / totalMs(beats));
  return beats.map((b) => ({ ...b, ms: Math.floor(b.ms * factor) }));
}

/** Quanto dura a batalha em 1× (ms), do jeito que a janela a toca na 1ª exibição: curta numa etapa já vencida. É o tempo
 *  que a tela fica travada se o jogador fechar a janela (battleLock.js). */
export const playbackMs = (replay, short = false) => totalMs(short ? shortBeats(replay) : buildBeats(replay));

/** Batida de um confronto só, já resolvido: usada para rever um confronto pela lista. */
export const reviewBeat = (index) => ({ kind: "fight", fights: [index], ms: 0, before: index });

export function fullHp(replay) {
  const racks = replay.structures.barracks;                                       // só o combate novo tem barracas
  const ancient = replay.structures.ancient;                                      // e as torres do ancient
  const side = () => ({
    ...Object.fromEntries(replay.lanes.map((l) => [l, [...replay.structures.towers]])), throne: replay.structures.throne,
    ...(racks ? { barracks: Object.fromEntries(replay.lanes.map((l) => [l, racks])) } : {}),
    ...(ancient ? { ancient: [...ancient] } : {}),
  });
  return { A: side(), B: side() };
}

// A loja de cada fase abre antes do primeiro confronto dela (inicial, fim do early, late).
const SHOP_OF_PHASE = { early: "inicial", mid: "fim do early", late: "late" };
const PHASE_ORDER = ["early", "mid", "late", "superlate"];

/** Chance estimada ao começar o confronto `i`: a da última loja feita antes dele, se a fase mudou desde o confronto
 *  anterior; senão a desse confronto. Evita a barra voltar atrás entre a loja e a luta. */
function winBefore(replay, i) {
  const prev = i > 0 ? replay.events[i - 1] : null;
  const first = replay.events[i];
  if (!replay.win || !first) return prev ? prev.win : replay.win?.start;
  const changed = !prev || PHASE_ORDER.indexOf(first.phase) > PHASE_ORDER.indexOf(prev.phase);
  return (changed ? replay.win.shops?.[SHOP_OF_PHASE[first.phase]] : null) ?? (prev ? prev.win : replay.win.start);
}

/** O que a tela mostra numa batida, com `progress` de 0 a 1: os abates aparecem um a um e só depois o push. */
export function frame(replay, beat, progress = 1) {
  const ev = replay.events;
  const prev = beat.before > 0 ? ev[beat.before - 1] : null;
  const out = {
    hp: prev ? prev.hp : fullHp(replay), bar: prev ? prev.bar : 0, dead: { A: new Set(), B: new Set() },
    win: prev ? prev.win : replay.win?.start, final: false,       // % de A vencer; só o fim da batalha é definitivo
    fights: [], kills: [], latest: [], applied: true, phase: prev?.phase ?? "early", t: prev?.t ?? 0,
  };
  out.start = out.hp;           // vida ao começar a batida: onde a luta é desenhada e o que o push atingiu
  if (beat.kind === "shop") {
    const next = ev[beat.before];
    out.phase = beat.shop === "late" ? "late" : beat.shop === "fim do early" ? "mid" : "early";
    out.t = next ? next.t : out.t;
    out.win = replay.win?.shops?.[beat.shop] ?? out.win;      // a loja muda o ouro gasto, a estimativa acompanha
    return out;
  }
  if (beat.kind === "end") {
    const last = ev[ev.length - 1];
    out.hp = last.hp;
    out.bar = replay.bar;
    out.dead = { A: new Set(last.dead.A), B: new Set(last.dead.B) };
    out.phase = replay.ended_phase;
    out.t = replay.minutes;
    if (out.win != null) { out.win = replay.winner === "A" ? 100 : 0; out.final = true; }
    return out;
  }
  if (beat.kind !== "fight") return out;

  const fights = beat.fights.map((i) => ev[i]);
  const last = fights[fights.length - 1];
  out.win = winBefore(replay, beat.fights[0]);
  const most = Math.max(...fights.map((f) => f.kills.length));
  const step = 1 / (most + 2);
  const shown = Math.max(0, Math.min(most, Math.floor(progress / step + 1e-9)));
  out.applied = progress >= step * (most + 1) - 1e-9;
  out.fights = fights;
  out.phase = last.phase;
  out.t = last.t;
  if (out.applied) { out.hp = last.hp; out.bar = last.bar; out.win = last.win ?? out.win; }
  for (const side of SIDES) {
    // mortos ao começar a batida (os que não caem nela) mais os abates já mostrados
    const dying = fights.flatMap((f) => f.kills.filter((k) => other(k.side) === side).map((k) => k.victim));
    const shot = fights.flatMap((f) => (f.shots ?? []).filter((x) => other(x.side) === side).map((x) => x.victim));
    out.dead[side] = new Set(last.dead[side].filter((p) => !dying.includes(p) && !shot.includes(p)));
    if (out.applied) for (const p of shot) out.dead[side].add(p);               // a torre abate depois da luta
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

/** Farm que a tela mostra na batida (E3): o bloco `farm` do último confronto já resolvido. `undefined` em replay sem farm
 *  (formato antigo), `null` antes do primeiro confronto. */
export function farmFor(replay, beat, view) {
  const ev = replay.events;
  if (!ev.length || !ev[0].farm) return undefined;
  let i;
  if (beat.kind === "end") i = ev.length - 1;
  else if (beat.kind === "fight") i = view.applied ? beat.fights[beat.fights.length - 1] : beat.before - 1;
  else i = (beat.before ?? 0) - 1;
  return i >= 0 ? ev[i].farm : null;
}

/** Chance estimada de vitória para a tela, em inteiros que somam 100: { you, them }. `null` sem estimativa (replay antigo). */
export function winChance(win) {
  if (typeof win !== "number" || Number.isNaN(win)) return null;
  const you = Math.max(0, Math.min(100, Math.round(win)));
  return { you, them: 100 - you };
}

/** Estrutura atingida por um push: a 1ª da trilha que perdeu vida (índice 0 a 2 da torre, "barracks", "a0" ou "a1" para as
 *  torres do ancient, ou "throne"). */
export function hitStructure(start, end, push) {
  const foe = other(push.side);
  const towers = start[foe][push.lane];
  const hit = towers.findIndex((v, i) => v > end[foe][push.lane][i]);
  if (hit >= 0) return hit;
  const racks = start[foe].barracks?.[push.lane];
  if (racks > end[foe].barracks?.[push.lane]) return "barracks";
  const anc = start[foe].ancient;
  const ancHit = anc ? anc.findIndex((v, i) => v > end[foe].ancient[i]) : -1;
  if (ancHit >= 0) return `a${ancHit}`;
  if (start[foe].throne > end[foe].throne) return "throne";
  const standing = towers.findIndex((v) => v > 0);          // sem dano: a primeira de pé
  const ancStanding = anc ? anc.findIndex((v) => v > 0) : -1;
  return standing >= 0 ? standing : racks > 0 ? "barracks" : ancStanding >= 0 ? `a${ancStanding}` : "throne";
}

export const heroName =(replay, side, pos) => replay.heroes[side].find((h) => h.pos === pos)?.hero ?? `posição ${pos}`;

const structureName = (f) => {
  if (f.structure === "throne") return f.side === "A" ? "o seu trono" : "o trono do adversário";
  const what = f.structure === "barracks" ? "barraca" : /^A\d$/.test(f.structure) ? `torre ${f.structure[1]} do ancient` : f.structure;
  const where = f.structure === "barracks" ? ` (${LANE_NAME[f.lane]})` : "";
  return f.side === "A" ? `a sua ${what}${where}` : `a ${what} do adversário${where}`;
};

/** A onda dos super e mega creeps no trono e o que caiu no confronto, para somar à frase. */
const aftermath = (f) => {
  const waves = (f.waves ?? []).map((w) => ` A onda dos ${w.mega ? "mega" : "super"} creeps ${
    w.side === "A" ? "do seu time tira" : "do adversário tira"} ${fmt(w.damage)} do ${w.side === "A" ? "ancient inimigo" : "seu ancient"}.`);
  return waves.join("") + (f.fell.length ? ` Caiu ${f.fell.map(structureName).join(", ")}.` : "");
};

/** Frase do resultado de um confronto, sempre do ponto de vista de quem joga (lado A). */
export function verdict(f) {
  if (!f.push) return `Mesmo número de vivos: ninguém avança.${aftermath(f)}`;
  const who = f.push.side === "A" ? "Você" : "O adversário";
  if (!f.push.damage) return `${who} fica com mais gente viva, mas não há estrutura ao alcance.${aftermath(f)}`;
  let text = `${who} avança ${IN_LANE[f.push.lane]}: ${fmt(f.push.damage)} de dano`;
  if (f.push.ace) text += ", com o time inimigo inteiro morto";
  return `${text}.${aftermath(f)}`;
}

/** Quem ganhou o confronto e o que o avanço causou até a próxima luta: { side, title, detail }. */
export function outcome(f) {
  const where = IN_LANE[f.lane];
  if (!f.push) return { side: null, title: `Ninguém venceu a luta ${where}`, detail: `Mesmo número de vivos: sem dano nas torres.${aftermath(f)}` };
  const { side, damage } = f.push;
  const title = `${side === "A" ? "Você venceu" : "O adversário venceu"} a luta ${where}`;
  if (!damage) return { side, title, detail: `Sem dano nas torres: nenhuma ao alcance.${aftermath(f)}` };
  const detail = `${fmt(damage)} de dano nas torres${IN_LANE[f.push.lane] === where ? "" : ` ${IN_LANE[f.push.lane]}`}.`;
  return { side, title, detail: detail + aftermath(f) };
}

/** Fila do Log de combate: tudo o que já acabou antes da batida `at`, o mais recente primeiro. */
export function pastEntries(replay, beats, at) {
  const out = [];
  for (const b of beats.slice(0, at)) {
    if (b.kind === "shop") {
      const rows = shopRows(replay, b.shop);
      if (rows.length) out.push({ kind: "shop", shop: b.shop, rows });
    }
    for (const i of b.fights ?? []) out.push({ kind: "fight", fight: replay.events[i] });
  }
  return out.reverse();
}

/** Compras dos heróis dos dois times numa loja, o seu time primeiro. */
export const shopRows = (replay, shop) => replay.shops.filter((s) => s.shop === shop && s.bought.length)
  .sort((x, y) => x.side.localeCompare(y.side) || x.pos - y.pos);

/** Itens de cada herói até a batida `at` (inclusive): { "A1": { items, fresh } }. `fresh` são os últimos,
 *  comprados desde a batida anterior. No combate novo saem o item que a evolução substitui, o vendido e o consumível
 *  que acabou. */
export function inventory(replay, beats, at) {
  const out = {};
  for (const side of SIDES) for (const h of replay.heroes[side]) out[`${side}${h.pos}`] = { items: [], fresh: 0 };
  if (replay.buys) {
    const beat = beats[at];
    if (!beat || beat.kind === "intro") return out;
    const upTo = beat.kind === "end" ? Infinity : beat.before;
    const prevUpTo = beat.kind === "shop" ? -1 : beats[at - 1].before;
    // na ordem do jogo: o consumível acaba antes das compras do mesmo momento
    const moves = [...(replay.expired ?? []).map((e) => ({ ...e, ends: true })), ...replay.buys]
      .sort((x, y) => x.after - y.after || Number(!x.ends) - Number(!y.ends));
    for (const b of moves) {
      if (b.after > upTo) continue;
      const slot = out[`${b.side}${b.pos}`];
      for (const name of b.ends ? [b.item] : [...b.replaces, ...(b.sold ?? [])]) {
        const i = slot.items.indexOf(name);
        if (i >= 0) slot.items.splice(i, 1);
      }
      if (b.ends) continue;
      slot.items.push(b.item);
      if (b.after > prevUpTo) slot.fresh += 1;
    }
    return out;
  }
  beats.slice(0, at + 1).forEach((b, i) => {
    if (b.kind !== "shop") return;
    for (const r of shopRows(replay, b.shop)) {
      const slot = out[`${r.side}${r.pos}`];
      slot.items.push(...r.bought);
      if (i === at) slot.fresh = r.bought.length;
    }
  });
  return out;
}

/** Nível de cada herói no que a tela mostra: { "A1": 6 }. `null` em replay sem nível (antes do combate novo). */
export function levels(replay, beat) {
  if (!replay.buys) return null;
  const out = {};
  if (beat.kind === "end") {
    for (const side of SIDES) for (const r of replay.stats[side]) out[`${side}${r.pos}`] = r.level;
    return out;
  }
  const index = beat.fights ? beat.fights[beat.fights.length - 1] : Math.min(beat.before, replay.events.length - 1);
  for (const side of SIDES) replay.events[index].levels[side].forEach((level, i) => { out[`${side}${i + 1}`] = level; });
  return out;
}

const ULTIMATES = [6, 12, 18];

/** Destaques de um confronto do combate novo: primeiro abate, sequência derrubada e quem chega com a ultimate nova. */
export function highlights(replay, fight) {
  if (!replay.buys) return [];
  const out = [];
  const index = fight.seq - 1;
  for (const x of fight.fell.filter((y) => y.structure === "barracks")) {
    const side = other(x.side);
    const team = side === "A" ? "do seu time" : "do adversário";
    const mega = Object.values(fight.hp[x.side].barracks).every((v) => v <= 0);
    out.push({ side, text: mega ? `Mega creeps ${team}!` : `Super creeps ${team} ${IN_LANE[x.lane]}.` });
  }
  for (const h of fight.high ?? []) {
    const mine = h.side === "A";
    out.push({ side: h.side, text: h.at === "barracks"
      ? `${mine ? "Você defende" : "O adversário defende"} a barraca ${IN_LANE[fight.lane]} no high-ground.`
      : h.on ? `${mine ? "Seu ancient tem" : "O ancient do adversário tem"} high-ground: as torres atiram forte.`
        : `Sem high-ground: ${mine ? "seu ancient perdeu" : "o ancient do adversário perdeu"} a vantagem para os mega creeps.` });
  }
  for (const c of fight.counters ?? []) {           // vantagem entre heróis (lote F): nunca fica escondida
    const mine = c.side === "A";
    out.push({ side: c.side, text: `${heroName(replay, c.side, c.pos)} tem vantagem sobre ${heroName(replay, mine ? "B" : "A", c.vs_pos)} (+${Math.round(c.force * 100)}% de poder).` });
  }
  for (const e of fight.fx ?? []) {                  // itens na luta (lotes G e H)
    const who = heroName(replay, e.side, e.pos);
    const foe = e.side === "A" ? "B" : "A";
    const target = e.target ? heroName(replay, e.tag === "CURA" ? e.side : foe, e.target) : "";
    const text = {
      EXPLODE: `${who} abate ${target} logo no começo.`,
      AREA: `${who} leva mais um: ${target}.`,
      SALVA: `${who} escapa da morte.`,
      FUGA: `${who} foge da luta com vida.`,
      CURA: `${who} salva ${target}.`,
      IMUNE: `${who} ignora o efeito inimigo.`,
      REFLETE: `${who} leva ${target} junto.`,
      TRAVA: `O controle de ${who} escolhe ${target}.`,
    }[e.tag];
    if (text) out.push({ side: e.side, text });
  }
  if (fight.split) out.push({ side: fight.split.side, text: `${fight.split.side === "A" ? "Seu time empurra" : "O adversário empurra"} ${IN_LANE[fight.split.lane]} enquanto a luta acontece: ${fmt(fight.split.damage)} de dano.` });
  for (const s of fight.shots ?? []) {
    out.push({ side: s.side, text: `A torre ${s.tower} do ancient ${s.side === "A" ? "do seu time" : "do adversário"} abate ${heroName(replay, s.side === "A" ? "B" : "A", s.victim)}.` });
  }
  for (const side of SIDES) {
    for (const pos of side === "A" ? fight.a : fight.b) {
      const now = fight.levels[side][pos - 1];
      const before = replay.events.slice(0, index).reduce((top, f) => (
        (side === "A" ? f.a : f.b).includes(pos) ? Math.max(top, f.levels[side][pos - 1]) : top), 0);
      const reached = ULTIMATES.filter((u) => u <= now && u > before).pop();
      if (reached) out.push({ side, text: `${heroName(replay, side, pos)} chega com o nível ${reached}.` });
    }
  }
  for (const k of fight.kills) {
    const killer = heroName(replay, k.side, k.killer);
    const victim = heroName(replay, other(k.side), k.victim);
    if (k.streak) out.push({ side: k.side, text: `Fim da sequência! ${killer} derruba ${victim}: +${k.gold} de ouro, +${k.xp} XP.` });
    else if (k.first) out.push({ side: k.side, text: `Primeiro abate: ${killer} derruba ${victim}: +${k.gold} de ouro.` });
  }
  return out;
}

/** Abates e mortes de cada herói até o que a tela já mostrou: { "A1": { k, d } }. */
export function score(replay, beat, view) {
  const out = {};
  for (const side of SIDES) for (const h of replay.heroes[side]) out[`${side}${h.pos}`] = { k: 0, d: 0, a: 0 };
  const done = replay.events.slice(0, beat.before).flatMap((f) => f.kills);
  for (const k of [...done, ...view.kills]) {
    if (k.killer) out[`${k.side}${k.killer}`].k += 1;
    for (const p of k.assists ?? []) out[`${k.side}${p}`].a += 1;
    out[`${other(k.side)}${k.victim}`].d += 1;
  }
  // mortes pelo tiro das torres do ancient: contam como morte, sem abate de ninguém
  const shots = [...replay.events.slice(0, beat.before), ...(view.applied ? view.fights : [])].flatMap((f) => f.shots ?? []);
  for (const s of new Set(shots)) out[`${other(s.side)}${s.victim}`].d += 1;
  return out;
}
