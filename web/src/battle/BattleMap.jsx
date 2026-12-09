import { IN_LANE, fmt, hitStructure } from "./timeline.js";

// Minimapa próprio (bíblia §1.2: sem o minimapa oficial e sem "Radiant/Dire"). Você embaixo à esquerda (verde),
// adversário em cima à direita (vermelho). O motor não tem posição: a luta é desenhada entre as torres de pé da
// trilha. Vida das estruturas e mortos vêm do replay.
const PATHS = {                       // sempre da sua base para a do adversário
  top: [[80, 520], [66, 480], [66, 120], [84, 84], [120, 66], [480, 66], [520, 80]],
  mid: [[80, 520], [520, 80]],
  bot: [[80, 520], [120, 534], [480, 534], [516, 516], [534, 480], [534, 120], [520, 80]],
};
const AT = { A: [0.40, 0.27, 0.14], B: [0.60, 0.73, 0.86] };   // T1, T2, T3 ao longo da trilha
const RACKS_AT = { A: 0.075, B: 0.925 };                       // barraca: entre a T3 e o trono
const BASE = { A: [80, 520], B: [520, 80] };
const ANC = { A: [[124, 506], [94, 476]], B: [[476, 94], [506, 124]] };   // as duas torres do ancient, ao lado do trono
const COLOR = { A: "var(--luz)", B: "var(--sombra)" };
const other = (s) => (s === "A" ? "B" : "A");

function point(lane, s) {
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

function front(hp, side, lane) {
  const i = hp[side][lane].findIndex((x) => x > 0);
  return i < 0 ? (side === "A" ? 0.08 : 0.92) : AT[side][i];
}

const diamond = (x, y, r) => `M${x} ${y - r}L${x + r} ${y}L${x} ${y + r}L${x - r} ${y}Z`;

function Barracks({ lane, side, value, max }) {
  const [x, y] = point(lane, RACKS_AT[side]);
  const color = COLOR[side];
  if (value <= 0) return <path className="bt-ruin" d={`M${x - 6} ${y - 6}l12 12M${x + 6} ${y - 6}l-12 12`} stroke={color} />;
  return (
    <g>
      <path d={diamond(x, y, 12)} className="bt-tower" stroke={color} />
      <path d={diamond(x, y, 9 * Math.sqrt(value / max))} fill={color} />
    </g>
  );
}

function AncientTower({ side, index, value, max }) {
  const [x, y] = ANC[side][index];
  const color = COLOR[side];
  if (value <= 0) return <path className="bt-ruin" d={`M${x - 7} ${y - 7}l14 14M${x + 7} ${y - 7}l-14 14`} stroke={color} />;
  return (
    <g>
      <path d={diamond(x, y, 13)} className="bt-tower" stroke={color} strokeWidth="3" />
      <rect x={x - 6} y={y + 6 - 12 * (value / max)} width="12" height={12 * (value / max)} fill={color} />
    </g>
  );
}

function Structures({ structures, lanes, hp }) {
  return ["A", "B"].map((side) => {
    const color = COLOR[side];
    const [tx, ty] = BASE[side];
    const throne = hp[side].throne;
    return (
      <g key={side}>
        {lanes.flatMap((lane) => hp[side][lane].map((v, i) => {
          const [x, y] = point(lane, AT[side][i]);
          const max = structures.towers[i];
          if (v <= 0) {
            return <path key={`${lane}${i}`} className="bt-ruin" d={`M${x - 7} ${y - 7}l14 14M${x + 7} ${y - 7}l-14 14`} stroke={color} />;
          }
          return (
            <g key={`${lane}${i}`}>
              <rect x={x - 11} y={y - 11} width="22" height="22" rx="3" className="bt-tower" stroke={color} />
              <rect x={x - 8} y={y + 8 - 16 * (v / max)} width="16" height={16 * (v / max)} fill={color} />
            </g>
          );
        }))}
        {hp[side].barracks && lanes.map((lane) => (
          <Barracks key={lane} lane={lane} side={side} value={hp[side].barracks[lane]} max={structures.barracks} />
        ))}
        {hp[side].ancient && hp[side].ancient.map((v, i) => (
          <AncientTower key={i} side={side} index={i} value={v} max={structures.ancient[i]} />
        ))}
        <circle cx={tx} cy={ty} r="32" className="bt-tower" stroke={color} strokeWidth="4" />
        <circle cx={tx} cy={ty} r={26 * Math.sqrt(Math.max(0, throne) / structures.throne)} fill={color} opacity="0.75" />
        <text x={tx} y={ty + 6} textAnchor="middle" className="bt-throne-label">{side === "A" ? "VOCÊ" : "ELE"}</text>
      </g>
    );
  });
}

// E3-c: as ondas de creeps de cada lado. Quem sofre super ou mega creeps vê a fileira do inimigo mais forte e maior.
const WAVE = { normal: { n: 3, r: 2.5 }, super: { n: 4, r: 4.2 }, mega: { n: 5, r: 5.8 } };

function Creeps({ lanes, farm }) {
  return (
    <g className="bt-creeps" aria-hidden="true">
      {lanes.flatMap((lane) => ["A", "B"].map((side) => {
        const state = farm.lanes?.[lane]?.[side]?.creeps ?? "normal";
        const { n, r } = WAVE[state];
        const sender = other(side);
        const from = 0.5;                                              // a fileira marcha do meio da trilha para quem sofre
        const dots = Array.from({ length: n }, (_, i) => point(lane, side === "A" ? from - 0.06 - i * 0.032 : from + 0.06 + i * 0.032));
        const [lx, ly] = dots[0];
        return (
          <g key={`${lane}${side}`}>
            {dots.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={r} fill={COLOR[sender]} stroke={state === "normal" ? "none" : "var(--ouro)"} strokeWidth="1.5" />)}
            {state !== "normal" && <text x={lx} y={ly - r - 4} textAnchor="middle" fill={COLOR[sender]}>{state === "mega" ? "Mega" : "Super"}</text>}
          </g>
        );
      }))}
    </g>
  );
}

function Marker({ side, pos, x, y, down, image }) {
  const color = COLOR[side];
  return (
    <g className="bt-marker">
      <circle cx={x} cy={y} r="14" className="bt-tower" stroke={color} style={down || image ? undefined : { fill: color }} />
      {down ? (
        <path d={`M${x - 6} ${y - 6}l12 12M${x + 6} ${y - 6}l-12 12`} stroke={color} strokeWidth="3" />
      ) : image ? (
        <image href={image} x={x - 12} y={y - 12} width="24" height="24" preserveAspectRatio="xMidYMid slice" style={{ clipPath: "circle(50%)" }} />
      ) : (
        <text x={x} y={y + 5} textAnchor="middle" className="bt-marker-pos">{pos}</text>
      )}
    </g>
  );
}

export default function BattleMap({ structures, lanes, view, heroImage, farm }) {
  const { hp, start, dead, fights, latest, applied } = view;
  const where = fights.map((f) => IN_LANE[f.lane]).join(", ");
  return (
    <svg className="bt-map" viewBox="0 0 600 600" role="img"
      aria-label={fights.length ? `Minimapa: confronto ${where}` : "Minimapa com as três trilhas"}>
      <rect width="600" height="600" className="bt-ground" />
      <path d="M40 40 L560 560" className="bt-river" />
      {lanes.map((lane) => <polyline key={lane} points={PATHS[lane].join(" ")} className="bt-lane" />)}
      <text x="300" y="38" textAnchor="middle" className="bt-lane-label">rota de cima</text>
      <text x="300" y="580" textAnchor="middle" className="bt-lane-label">rota de baixo</text>
      <Structures structures={structures} lanes={lanes} hp={hp} />
      {farm && <Creeps lanes={lanes} farm={farm} />}
      {fights.map((f) => {
        const [x, y] = point(f.lane, (front(start, "A", f.lane) + front(start, "B", f.lane)) / 2);
        const at = (side, list, pos) => {
          const dx = side === "A" ? -1 : 1;
          const off = (list.indexOf(pos) - (list.length - 1) / 2) * 24;
          return [x + dx * 20 + off * 0.72, y - dx * 20 + off * 0.72];
        };
        const kill = latest.find((k) => k.seq === f.seq && k.killer);
        const from = kill && at(kill.side, kill.side === "A" ? f.a : f.b, kill.killer);
        const to = kill && at(other(kill.side), kill.side === "A" ? f.b : f.a, kill.victim);
        return (
          <g key={f.seq}>
            <circle cx={x} cy={y} r="42" className="bt-fight" />
            {(f.high ?? []).map((h) => (
              <g key={`hg${h.side}`}>
                <circle cx={x} cy={y} r={h.side === "A" ? 52 : 58} className={h.on ? "bt-high" : "bt-high bt-high-off"} stroke={COLOR[h.side]} />
                <text x={x + (h.side === "A" ? -46 : 46)} y={y - 54} textAnchor="middle" className="bt-high-label" fill={COLOR[h.side]}>
                  {h.on ? "HG" : "sem HG"}
                </text>
              </g>
            ))}
            {(f.shots ?? []).map((sh) => {
              const list = sh.side === "A" ? f.b : f.a;
              const [vx, vy] = at(other(sh.side), list, sh.victim);
              const [sx, sy] = ANC[sh.side][sh.tower - 1];
              return (
                <g key={`shot${sh.tower}${sh.side}`} className="bt-hit">
                  <line x1={sx} y1={sy} x2={vx} y2={vy} className="bt-killline" stroke={COLOR[sh.side]} strokeDasharray="4 6" />
                </g>
              );
            })}
            {[["A", f.a], ["B", f.b]].flatMap(([side, list]) => list.map((pos) => {
              const [mx, my] = at(side, list, pos);
              return <Marker key={`${side}${pos}`} side={side} pos={pos} x={mx} y={my}
                down={dead[side].has(pos)} image={heroImage?.(side, pos)} />;
            }))}
            {kill && !applied && (
              <g key={`${kill.side}${kill.victim}`} className="bt-hit">
                <line x1={from[0]} y1={from[1]} x2={to[0]} y2={to[1]} className="bt-killline" stroke={COLOR[kill.side]} />
                <circle cx={from[0]} cy={from[1]} r="18" fill="none" stroke={COLOR[kill.side]} strokeWidth="4" />
              </g>
            )}
          </g>
        );
      })}
      {applied && fights.filter((f) => f.push).map((f) => {
        const foe = other(f.push.side);
        const hit = hitStructure(start, hp, f.push);
        const anc = typeof hit === "string" && /^a\d$/.test(hit);
        const [px, py] = hit === "throne" ? BASE[foe] : anc ? ANC[foe][Number(hit[1])]
          : point(f.push.lane, hit === "barracks" ? RACKS_AT[foe] : AT[foe][hit]);
        const color = COLOR[f.push.side];
        return (
          <g key={`push${f.seq}`} className="bt-hit">
            <circle cx={px} cy={py} r={hit === "throne" ? 40 : 24} fill="none" stroke={color} strokeWidth="3" strokeDasharray="6 4" />
            {f.push.damage > 0 && (
              <text x={Math.min(540, Math.max(60, px))} y={py < 90 ? py + 48 : py - 32} textAnchor="middle" className="bt-damage" fill={color}>
                −{fmt(f.push.damage)}
              </text>
            )}
          </g>
        );
      })}
    </svg>
  );
}
