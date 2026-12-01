// Console de eventos do playtester (PLAN-DOTA86-011 §4, SPEC-DOTA86-012 PT3b): funções puras sobre Match.trace.
// O trace vem pronto do motor (`play_match(..., trace=True)`); aqui só se filtra e se confere a conta.

export const TYPES = [
  ["loja", "Loja"], ["duelo", "Duelo"], ["ouro", "Ouro"], ["fase", "Fase"], ["trono", "Trono"], ["resultado", "Resultado"],
];
export const LANES = [["safe", "Safe × Off"], ["mid", "Mid × Mid"], ["off", "Off × Safe"], ["fight3", "Luta 3v3"], ["fight5", "Teamfight 5v5"]];
export const EPS = 0.05;      // tolerância do critério T2 / U5

/** Chave do duelo, igual à do ReplayBoard ("fase:id"); null para eventos que não são duelo. */
export const duelKey = (ev) => (ev.type === "duelo" ? `${ev.phase}:${ev.detail.duel}` : ev.type === "trono" ? `${ev.phase}:${ev.detail.duel}` : null);

const heroName = (cat, id) => cat?.hero?.[id]?.name ?? id;

/** Nomes de herói citados no evento, por lado ({A: [...], B: [...]}), para a busca. */
export function heroesOf(ev, cat) {
  const d = ev.detail ?? {};
  if (ev.type === "duelo") return { A: d.A.heroes.map((f) => heroName(cat, f.hero)), B: d.B.heroes.map((f) => heroName(cat, f.hero)) };
  if (ev.type === "loja") {
    const out = { A: [], B: [] };
    for (const r of d.purchases ?? []) out[r.side]?.push(r.hero);
    return out;
  }
  if (ev.type === "ouro") {
    return Object.fromEntries(["A", "B"].map((s) => [s, Object.values(d[s]?.positions ?? {}).map((x) => x.hero)]));
  }
  return { A: [], B: [] };
}

/**
 * Filtra os eventos. f = { types: Set, lane: id | "", side: "" | "A" | "B", q: texto }.
 * Lane vale só para duelos (os outros tipos somem quando há lane). Lado: duelos vencidos pelo lado;
 * loja e ouro ficam (o detalhe mostra só aquele lado). Busca: herói citado (no lado escolhido, se houver).
 */
export function filterEvents(events, f, cat) {
  const q = (f.q ?? "").trim().toLowerCase();
  return events.filter((ev) => {
    if (f.types && !f.types.has(ev.type)) return false;
    if (f.lane && !(ev.type === "duelo" && ev.detail.duel === f.lane)) return false;
    if (f.side && ev.type === "duelo" && ev.detail.winner !== f.side) return false;
    if (q) {
      const h = heroesOf(ev, cat);
      const names = f.side ? h[f.side] : [...h.A, ...h.B];
      if (!names.some((n) => String(n).toLowerCase().includes(q))) return false;
    }
    return true;
  });
}

/** Poder de um herói refeito pelos fatores: (base × potencial + itens + fixo) × passivo × nível × sinergia × tática × time. */
export function heroProduct(f) {
  const raw = f.base * f.hero_potential + f.item_sum + f.flat;
  return raw * f.passive_mult * f.level_mult * f.synergy * f.tactic_mult * f.team_mult;
}

/**
 * Confere a conta de um duelo (U5): cada herói fecha com o próprio pw e a soma × rolagem fecha com o poder do lado.
 * Devolve { ok, sides: { A: { sum, total, ok }, B: ... } }.
 */
export function checkDuel(detail) {
  const sides = {};
  for (const s of ["A", "B"]) {
    const side = detail[s];
    const heroesOk = side.heroes.every((f) => Math.abs(heroProduct(f) - f.pw) <= EPS);
    const sum = side.heroes.reduce((n, f) => n + heroProduct(f), 0);
    const total = sum * side.roll;
    sides[s] = { sum, total, ok: heroesOk && Math.abs(total - side.pw) <= EPS };
  }
  return { ok: sides.A.ok && sides.B.ok, sides };
}

/** Número curto pt-BR (1 casa) e multiplicador (2 casas). */
export const n1 = (x) => (x ?? 0).toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
export const x2 = (x) => `×${(x ?? 0).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
