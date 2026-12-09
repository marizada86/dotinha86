// Geometria do minimapa da batalha (PLAN-DOTA86-076). Tudo em coordenadas do viewBox 600×600; o motor não tem posição,
// então o desenho nasce daqui. Você embaixo à esquerda (A), o adversário em cima à direita (B); B é A girado 180°.
export const VIEW = 600;
export const PATHS = {                       // sempre da sua base para a do adversário
  top: [[80, 520], [66, 480], [66, 120], [84, 84], [120, 66], [480, 66], [520, 80]],
  mid: [[80, 520], [520, 80]],
  bot: [[80, 520], [120, 534], [480, 534], [516, 516], [534, 480], [534, 120], [520, 80]],
};
export const AT = { A: [0.40, 0.27, 0.14], B: [0.60, 0.73, 0.86] };   // T1, T2, T3 ao longo da trilha
// Ordem em cada trilha, da base para fora: trono, torres do ancient (T4), barraca, T3, escada (rampa), T2, T1. A T3 e a barraca
// ficam no alto; a escada é o que se sobe para chegar à T3.
export const RACKS_AT = { A: 0.075, B: 0.925 };                       // barraca: entre a T3 e as torres do ancient
export const RAMP_AT = { A: 0.19, B: 0.81 };                           // escada: entre a T2 e a T3
export const HOLD_AT = { A: 0.105, B: 0.895 };                         // onde se luta pela barraca: logo à frente dela
export const BASE = { A: [80, 520], B: [520, 80] };
export const ANC = { A: [[124, 506], [94, 476]], B: [[476, 94], [506, 124]] };   // as duas torres do ancient

const spin = ([x, y]) => [VIEW - x, VIEW - y];
const PLATEAU_A = [[24, 354], [110, 354], [166, 432], [248, 530], [258, 576], [24, 576]];     // inclui a T3 e a barraca de cada trilha
export const PLATEAU = { A: PLATEAU_A, B: PLATEAU_A.map(spin) };       // o terreno alto de cada base
export const TERRACE = { A: [102, 498, 70], B: [498, 102, 70] };       // degrau interno do ancient (círculo recortado no platô)

export function point(lane, s) {
  const p = PATHS[lane];
  const seg = p.slice(1).map((q, i) => Math.hypot(q[0] - p[i][0], q[1] - p[i][1]));
  let left = s * seg.reduce((x, y) => x + y, 0);
  for (let i = 0; i < seg.length; i++) {
    if (left <= seg[i]) {
      const f = left / seg[i];
      return [p[i][0] + (p[i + 1][0] - p[i][0]) * f, p[i][1] + (p[i + 1][1] - p[i][1]) * f];
    }
    left -= seg[i];
  }
  return p[p.length - 1];
}

// direção da trilha (da base A para a B) no ponto s, vetor unitário
export function tangent(lane, s) {
  const a = point(lane, Math.max(0, s - 0.01)), b = point(lane, Math.min(1, s + 0.01));
  const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  return [(b[0] - a[0]) / d, (b[1] - a[1]) / d];
}

export function inPolygon([x, y], poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}
export const onPlateau = (side, p) => inPolygon(p, PLATEAU[side]);

// a rampa de uma trilha e lado: centro e ângulo (graus) da trilha ali
export function ramp(lane, side) {
  const [x, y] = point(lane, RAMP_AT[side]);
  const [tx, ty] = tangent(lane, RAMP_AT[side]);
  return { x, y, angle: (Math.atan2(ty, tx) * 180) / Math.PI, t: [tx, ty] };
}

// Onde desenhar o confronto de uma trilha. `defender` é o lado com high-ground ali (ou null): a luta sobe até a rampa, com o
// defensor no topo e o atacante na base. Sem defensor no alto, nada muda: os dois lados ficam no meio das frentes.
export function fightSpot(lane, defender, mid) {
  if (!defender) return { x: mid[0], y: mid[1], ramp: false, t: null };
  const [x, y] = point(lane, HOLD_AT[defender]);
  const [tx, ty] = tangent(lane, HOLD_AT[defender]);
  return { x, y, ramp: true, t: [tx, ty] };
}

// ---- decoração (sem efeito de jogo): mata e bolsões de farm ----
export const CAMPS = [[150, 360], [240, 450], [450, 240], [360, 150], [130, 210], [470, 390], [230, 130], [370, 470]];

function distToPath(path, [x, y]) {
  let best = Infinity;
  for (let i = 1; i < path.length; i++) {
    const [ax, ay] = path[i - 1], [bx, by] = path[i];
    const l2 = (bx - ax) ** 2 + (by - ay) ** 2;
    const u = l2 ? Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l2)) : 0;
    best = Math.min(best, Math.hypot(x - (ax + u * (bx - ax)), y - (ay + u * (by - ay))));
  }
  return best;
}

function makeTrees() {
  let seed = 7;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
  const trees = [];
  for (let tries = 0; trees.length < 150 && tries < 4000; tries++) {
    const p = [20 + rnd() * 560, 20 + rnd() * 560];
    if (Object.values(PATHS).some((path) => distToPath(path, p) < 26)) continue;
    if (Math.abs(p[0] - p[1]) / Math.SQRT2 < 34) continue;                       // rio
    if (onPlateau("A", p) || onPlateau("B", p)) continue;
    if (inPolygon(p, PLATEAU.A.map(([x, y]) => [x + (x > 100 ? 14 : 0), y - 14])) || inPolygon(p, PLATEAU.B.map(([x, y]) => [x - (x < 500 ? 14 : 0), y + 14]))) continue;
    if (CAMPS.some((c) => Math.hypot(c[0] - p[0], c[1] - p[1]) < 34)) continue;
    if (trees.some((t) => Math.hypot(t[0] - p[0], t[1] - p[1]) < 15)) continue;
    trees.push(p);
  }
  return trees;
}
export const TREES = makeTrees();
