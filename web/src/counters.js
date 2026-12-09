// Vantagens entre heróis (PLAN-DOTA86-075 lote F) na preparação do desafio. O catálogo traz `cat.counters` só com o combate
// novo; sem ele nada aparece. Mesma conta do motor: cada herói com vantagem soma 3% (leve) ou 6% (forte), a soma de cada lado
// fica limitada a ±12% e o ajuste do lado é o que ele soma menos o que o outro soma.

/** Vantagens ativas entre os dois times. `mine` e `theirs`: [{ pos, hero }] (hero = id do herói). */
export function counterRows(cat, mine, theirs) {
  const pairs = cat?.counters?.pairs;
  if (!pairs?.length) return [];
  const table = new Map(pairs.map((p) => [`${p.adv}>${p.vs}`, p]));
  const out = [];
  for (const [side, a, b] of [["mine", mine, theirs], ["theirs", theirs, mine]]) {
    for (const x of a) for (const y of b) {
      const hit = x.hero && y.hero && table.get(`${x.hero}>${y.hero}`);
      if (hit) out.push({ side, pos: x.pos, vsPos: y.pos, hero: x.hero, vs: y.hero, force: hit.force, reason: hit.reason, value: cat.counters.force[hit.force] });
    }
  }
  return out;
}

/** Ajuste de poder de cada lado, como o motor calcula: { mine, theirs } em fração (0,06 = +6%). */
export function counterEdge(cat, rows) {
  const cap = cat?.counters?.cap ?? 0;
  const got = { mine: 0, theirs: 0 };
  for (const r of rows) got[r.side] += r.value;
  for (const k of Object.keys(got)) got[k] = Math.min(cap, got[k]);
  return { mine: got.mine - got.theirs, theirs: got.theirs - got.mine };
}

/** Por posição: quantas vantagens e desvantagens o herói tem no confronto. { mine: {1: {up, down}}, theirs: {...} } */
export function counterMarks(rows) {
  const out = { mine: {}, theirs: {} };
  const bump = (side, pos, key) => { const m = (out[side][pos] ??= { up: 0, down: 0 }); m[key] += 1; };
  for (const r of rows) {
    bump(r.side, r.pos, "up");
    bump(r.side === "mine" ? "theirs" : "mine", r.vsPos, "down");
  }
  return out;
}
