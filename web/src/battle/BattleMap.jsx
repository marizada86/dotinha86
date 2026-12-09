import { IN_LANE, fmt, hitStructure } from "./timeline.js";
import { creepLabel } from "./heroState.js";
import { ANC, AT, BASE, CAMPS, PATHS, PLATEAU, RACKS_AT, TERRACE, TREES, fightSpot, point, ramp } from "./mapGeometry.js";

// Minimapa próprio (bíblia §1.2: sem o minimapa oficial e sem "Radiant/Dire"). Você embaixo à esquerda (verde),
// adversário em cima à direita (vermelho). O motor não tem posição: a luta é desenhada entre as torres de pé da
// trilha. Vida das estruturas e mortos vêm do replay.
const COLOR = { A: "var(--luz)", B: "var(--sombra)" };
const other = (s) => (s === "A" ? "B" : "A");

function front(hp, side, lane) {
  const i = hp[side][lane].findIndex((x) => x > 0);
  return i < 0 ? (side === "A" ? 0.08 : 0.92) : AT[side][i];
}

const diamond = (x, y, r) => `M${x} ${y - r}L${x + r} ${y}L${x} ${y + r}L${x - r} ${y}Z`;

// A barraca é uma casinha (telhado e parede), para não se confundir com as torres (quadrado da trilha, losango do ancient)
const house = (x, y, k) => `M${x - 11 * k} ${y + 8 * k}V${y - 2 * k}L${x} ${y - 11 * k}L${x + 11 * k} ${y - 2 * k}V${y + 8 * k}Z`;

function Barracks({ lane, side, value, max }) {
  const [x, y] = point(lane, RACKS_AT[side]);
  const color = COLOR[side];
  if (value <= 0) return <path className="bt-ruin" d={`M${x - 6} ${y - 6}l12 12M${x + 6} ${y - 6}l-12 12`} stroke={color} />;
  return (
    <g>
      <path d={house(x, y, 1)} className="bt-tower" stroke={color} strokeLinejoin="round" />
      <path d={house(x, y, 0.75 * Math.sqrt(value / max))} fill={color} />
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

const tri = ([x, y]) => `M${x.toFixed(0)} ${(y - 5).toFixed(0)}l4 9h-8z`;
const FOREST = TREES.map(tri).join("");

// PLAN-076: chão baixo (mata, rio, bolsões de farm), os dois platôs de high-ground, as rotas e as rampas.
// `hg[lado+rota]` é verdadeiro/falso quando há luta ali com um defensor no alto; `lit[lado]`, quando o high-ground está ativo.
function Terrain({ lanes, hg, lit }) {
  return (
    <g>
      <rect width="600" height="600" className="bt-ground" />
      <path d={FOREST} className="bt-forest" />
      {CAMPS.map(([x, y]) => <circle key={`${x}${y}`} cx={x} cy={y} r="9" className="bt-camp" />)}
      <path d="M40 40 L560 560" className="bt-river" />
      <defs>
        {["A", "B"].map((side) => <clipPath key={side} id={`bt-plateau-${side}`}><polygon points={PLATEAU[side].join(" ")} /></clipPath>)}
      </defs>
      {["A", "B"].map((side) => (
        <g key={side} className={lit[side] ? "bt-plateau on" : "bt-plateau"} style={{ "--dono": COLOR[side] }}>
          <polygon points={PLATEAU[side].join(" ")} className="bt-cliff" transform="translate(4 4)" />
          <polygon points={PLATEAU[side].join(" ")} className="bt-high-ground" />
          <circle cx={TERRACE[side][0]} cy={TERRACE[side][1]} r={TERRACE[side][2]} className="bt-terrace" clipPath={`url(#bt-plateau-${side})`} />
        </g>
      ))}
      {lanes.map((lane) => <polyline key={lane} points={PATHS[lane].join(" ")} className="bt-lane" />)}
      {lanes.flatMap((lane) => ["A", "B"].map((side) => {
        const { x, y, angle } = ramp(lane, side);
        const open = hg[`${side}${lane}`] === false;
        return (
          <g key={`${lane}${side}`} transform={`translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${angle.toFixed(1)})`}
            className={open ? "bt-ramp open" : "bt-ramp"} style={{ "--dono": COLOR[side] }}>
            <rect x="-13" y="-17" width="26" height="34" rx="3" />
            <path d="M-6 -14V14M0 -14V14M6 -14V14" />
          </g>
        );
      }))}
    </g>
  );
}

function RampLabels({ hg }) {
  return Object.entries(hg).map(([key, on]) => {
    const side = key[0], lane = key.slice(1);
    const { x, y, t } = ramp(lane, side);
    let n = [-t[1], t[0]];
    if (n[0] * (300 - x) + n[1] * (300 - y) < 0) n = [-n[0], -n[1]];
    return <text key={key} x={x + n[0] * 72} y={y + n[1] * 72 + 4} textAnchor="middle" className="bt-high-label" fill={COLOR[side]}>{on ? "HG" : "sem HG"}</text>;
  });
}

// PLAN-077 N4: sem creeps andando nas rotas. O estado de cada rota (super ou mega) vira um selo junto à barraca do lado que sofre.
function CreepBadges({ lanes, farm }) {
  return (
    <g className="bt-creeps" aria-hidden="true">
      {lanes.flatMap((lane) => ["A", "B"].map((side) => {
        const state = farm.lanes?.[lane]?.[side]?.creeps ?? "normal";
        if (state === "normal") return null;
        const [x, y] = point(lane, RACKS_AT[side]);
        const t = ramp(lane, side).t;
        let n = [-t[1], t[0]];
        if (n[0] * (300 - x) + n[1] * (300 - y) < 0) n = [-n[0], -n[1]];
        const bx = x + n[0] * 26, by = y + n[1] * 26;
        return (
          <g key={`${lane}${side}`}>
            <circle cx={bx} cy={by} r="9" fill="var(--pedra-950)" stroke={COLOR[other(side)]} strokeWidth="2.5" />
            <text x={bx} y={by + 4} textAnchor="middle" fill="var(--ouro)">{state === "mega" ? "M" : "S"}</text>
          </g>
        );
      }))}
    </g>
  );
}

/** Legenda sob o mapa: como estão os creeps que cada lado enfrenta em cada rota. */
export function CreepLegend({ lanes, farm }) {
  if (!farm) return null;
  const NAME = { top: "cima", mid: "meio", bot: "baixo" };
  const row = (side, who) => (
    <span className="bt-legend-row" key={side}>
      <b className={side === "A" ? "ok" : "bad"}>{who}:</b>{" "}
      {lanes.map((lane, i) => `${i ? " · " : ""}${NAME[lane]} ${creepLabel(farm.lanes?.[lane]?.[side]?.creeps ?? "normal")}`).join("")}
    </span>
  );
  return <p className="bt-legend" aria-label="Creeps de cada rota">Creeps contra {row("A", "você")} {row("B", "ele")}</p>;
}

function Marker({ side, pos, x, y, down, image }) {
  const color = COLOR[side];
  const ring = `var(--slot-${pos})`;               // anel na cor do slot; o lado do time fica no fio de dentro
  return (
    <g className="bt-marker">
      <circle cx={x} cy={y} r="14" className="bt-tower" stroke={ring} strokeWidth="4" style={down || image ? undefined : { fill: color }} />
      <circle cx={x} cy={y} r="10.5" fill="none" stroke={color} strokeWidth="1.5" />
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
  const hg = {}, lit = {};
  for (const f of fights) for (const h of f.high ?? []) { hg[`${h.side}${f.lane}`] = h.on; if (h.on) lit[h.side] = true; }
  const ramps = Object.keys(hg).length > 0;
  return (
    <svg className="bt-map" viewBox="0 0 600 600" role="img"
      aria-label={fights.length ? `Minimapa: confronto ${where}${ramps ? ", na rampa do high-ground" : ""}` : "Minimapa com as três trilhas e a área de high-ground de cada base"}>
      <Terrain lanes={lanes} hg={hg} lit={lit} />
      <text x="300" y="38" textAnchor="middle" className="bt-lane-label">rota de cima</text>
      <text x="300" y="580" textAnchor="middle" className="bt-lane-label">rota de baixo</text>
      <Structures structures={structures} lanes={lanes} hp={hp} />
      {farm && <CreepBadges lanes={lanes} farm={farm} />}
      {fights.map((f) => {
        const spot = fightSpot(f.lane, (f.high ?? []).length === 1 ? f.high[0].side : null, point(f.lane, (front(start, "A", f.lane) + front(start, "B", f.lane)) / 2));
        const { x, y } = spot;
        const at = (side, list, pos) => {
          const dx = side === "A" ? -1 : 1;
          const off = (list.indexOf(pos) - (list.length - 1) / 2) * 24;
          if (spot.ramp) {                       // no alto fica quem defende; o atacante espera na base da rampa
            const [tx, ty] = spot.t;
            const d = dx * (side === f.high[0].side ? 26 : 16);
            return [x + tx * d - ty * off * 0.8, y + ty * d + tx * off * 0.8];
          }
          return [x + dx * 20 + off * 0.72, y - dx * 20 + off * 0.72];
        };
        const kill = latest.find((k) => k.seq === f.seq && k.killer);
        const from = kill && at(kill.side, kill.side === "A" ? f.a : f.b, kill.killer);
        const to = kill && at(other(kill.side), kill.side === "A" ? f.b : f.a, kill.victim);
        return (
          <g key={f.seq}>
            <circle cx={x} cy={y} r="42" className="bt-fight" />
            {(f.shots ?? []).map((sh) => {
              const list = sh.side === "A" ? f.b : f.a;
              const [vx, vy] = at(other(sh.side), list, sh.victim);
              const [sx, sy] = ANC[sh.side][sh.tower - 1];
              return (
                <g key={`shot${sh.tower}${sh.side}`} className="bt-hit">
                  {(() => {                            // alcance longe demais (luta na rampa do outro): só o início do tiro, apontando para a luta
                    const d = Math.hypot(vx - sx, vy - sy), k = d > 200 ? 90 / d : 1;
                    return <line x1={sx} y1={sy} x2={sx + (vx - sx) * k} y2={sy + (vy - sy) * k} className="bt-killline" stroke={COLOR[sh.side]} strokeDasharray="4 6" />;
                  })()}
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
      <RampLabels hg={hg} />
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
