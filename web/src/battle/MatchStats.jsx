import { PosGlyph } from "../Icons.jsx";
import { LANE_NAME, PHASE_NAME, fmt, heroName } from "./timeline.js";
import { advantageSeries, multiName, slotVar, streakName, streakSummary, timelineEvents } from "./heroState.js";

// Resumo da partida (PLAN-DOTA86-030): destaque de dano, tabela dos 10 heróis e as torres que caíram.
// Tudo vem do replay; partida gravada sem as estatísticas não mostra o resumo.
const int = (x) => Number(x).toLocaleString("pt-BR");

const PHASES = ["early", "mid", "late", "superlate"];

/** Placar por fase: abates, last hits e vantagem em estruturas ao fim de cada fase (combate novo). */
function PhaseBoard({ replay }) {
  if (!replay.buys || !replay.events.length) return null;
  const rows = PHASES.map((phase) => {
    const events = replay.events.filter((e) => e.phase === phase);
    if (!events.length) return null;
    const kills = (s) => events.reduce((n, e) => n + e.kills.filter((k) => k.side === s).length, 0);
    const last = events[events.length - 1];
    const lh = (s) => last.farm?.lh[s].reduce((a, b) => a + b, 0);
    return { phase, a: kills("A"), b: kills("B"), lhA: lh("A"), lhB: lh("B"), bar: last.bar };
  }).filter(Boolean);
  return (
    <table className="bt-phases">
      <caption>Placar por fase</caption>
      <thead>
        <tr><th scope="col">Fase</th><th scope="col">Abates</th><th scope="col"><abbr title="Last hits somados do time, ao fim da fase">LH</abbr></th><th scope="col">Vantagem</th></tr>
      </thead>
      <tbody>
        {rows.map((r) => (
          <tr key={r.phase}>
            <td>{PHASE_NAME[r.phase]}</td>
            <td>{r.a} × {r.b}</td>
            <td>{r.lhA ?? "—"} × {r.lhB ?? "—"}</td>
            <td className={r.bar > 0 ? "ok" : r.bar < 0 ? "bad" : ""}>{r.bar > 0 ? "você" : r.bar < 0 ? "adversário" : "empate"} ({fmt(Math.abs(r.bar))})</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

/** Vantagem de ouro e de XP do seu time ao longo da partida (positivo: você na frente). */
function AdvantageChart({ replay }) {
  const rows = advantageSeries(replay);
  if (rows.length < 3) return null;
  const W = 520, H = 150, pad = 34;
  const tMax = rows[rows.length - 1].t || 1;
  const m = Math.max(1, ...rows.flatMap((r) => [Math.abs(r.gold), Math.abs(r.xp)]));
  const x = (t) => pad + ((W - pad - 8) * t) / tMax;
  const y = (v) => H / 2 - ((H / 2 - 12) * v) / m;
  const line = (key) => rows.map((r) => `${x(r.t).toFixed(1)},${y(r[key]).toFixed(1)}`).join(" ");
  return (
    <figure className="bt-figure">
      <figcaption>Vantagem de ouro <span style={{ color: "var(--ouro)" }}>●</span> e de XP <span style={{ color: "var(--fragmento)" }}>●</span> do seu time</figcaption>
      <svg className="bt-chart" viewBox={`0 0 ${W} ${H}`} role="img"
        aria-label={`Vantagem de ouro e XP ao longo da partida. No fim: ${fmt(rows[rows.length - 1].gold)} de ouro e ${fmt(rows[rows.length - 1].xp)} de XP para ${rows[rows.length - 1].gold >= 0 ? "você" : "o adversário"}.`}>
        <line className="axis" x1={pad} x2={W - 8} y1={H / 2} y2={H / 2} />
        <polyline className="gold" points={line("gold")} />
        <polyline className="xp" points={line("xp")} />
        <text x="2" y="14">você</text><text x="2" y={H - 6}>ele</text>
        <text x={W - 8} y={H / 2 - 4} textAnchor="end">{Math.round(tMax)} min</text>
      </svg>
    </figure>
  );
}

function Table({ replay, side, name, top, heroImage, runs }) {
  const economy = Boolean(replay.buys);          // combate novo: nível, last hits, GPM e XPM
  const minutes = replay.minutes || 1;
  return (
    <table>
      <caption className={side === "A" ? "ok" : "bad"}>{name}</caption>
      <thead>
        <tr>
          <th scope="col">Herói</th>
          <th scope="col"><abbr title="Abates, mortes e assistências">A/M/As</abbr></th>
          <th scope="col">Dano</th>
          <th scope="col"><abbr title="Dano em torres e no trono">Torres</abbr></th>
          <th scope="col">Ouro</th>
          {economy && <th scope="col"><abbr title="Nível ao fim da partida">Nv</abbr></th>}
          {economy && <th scope="col"><abbr title="Last hits em creeps">LH</abbr></th>}
          {economy && <th scope="col"><abbr title="Ouro ganho por minuto">GPM</abbr></th>}
          {economy && <th scope="col"><abbr title="XP por minuto">XPM</abbr></th>}
          {economy && <th scope="col"><abbr title="Maior sequência de abates e maior multi-abate">Seq.</abbr></th>}
        </tr>
      </thead>
      <tbody>
        {replay.stats[side].map((r) => {
          const image = heroImage?.(side, r.pos);
          return (
            <tr key={r.pos} className={top.side === side && top.pos === r.pos ? "bt-best" : ""} style={{ "--slot": slotVar(r.pos), color: "var(--slot)" }}>
              <td>
                {image ? <img src={image} alt="" width="24" height="24" /> : <PosGlyph pos={r.pos} size={14} />} {heroName(replay, side, r.pos)}
              </td>
              <td>{r.kills}/{r.deaths}/{r.assists}</td>
              <td>{int(r.hero_damage)}</td>
              <td>{fmt(r.tower_damage)}</td>
              <td>{int(r.gold)}</td>
              {economy && <td>{r.level}</td>}
              {economy && <td>{r.lh}</td>}
              {economy && <td>{Math.round(Object.values(r.gold_by ?? {}).reduce((a, b) => a + b, 0) / minutes) || Math.round(r.gold / minutes)}</td>}
              {economy && <td>{Math.round((r.xp ?? 0) / minutes)}</td>}
              {economy && <td title={[streakName(runs?.[`${side}${r.pos}`]?.streak), multiName(runs?.[`${side}${r.pos}`]?.multi)].filter(Boolean).join(" · ")}>
                {runs?.[`${side}${r.pos}`] ? `${runs[`${side}${r.pos}`].streak}/${runs[`${side}${r.pos}`].multi}` : "—"}
              </td>}
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}

export default function MatchStats({ replay, opponent, heroImage }) {
  if (!replay.stats) return null;
  const all = ["A", "B"].flatMap((side) => replay.stats[side].map((r) => ({ ...r, side })));
  const top = all.reduce((best, r) => (r.hero_damage > best.hero_damage ? r : best));
  const runs = replay.buys ? streakSummary(replay) : null;
  const moments = replay.buys ? timelineEvents(replay, (side, pos) => heroName(replay, side, pos)) : [];
  const falls = replay.events.flatMap((f) => f.fell.map((x) => ({ ...x, t: f.t, phase: f.phase, seq: f.seq })));
  return (
    <section className="bt-stats" aria-label="Resumo da partida">
      <h3>Resumo da partida</h3>
      <p>
        Maior dano: <b>{heroName(replay, top.side, top.pos)}</b> ({top.side === "A" ? "seu time" : "adversário"}),
        {" "}{int(top.hero_damage)} de dano, {top.kills}/{top.deaths}/{top.assists}.
      </p>
      <Table replay={replay} side="A" name="Você" top={top} heroImage={heroImage} runs={runs} />
      <Table replay={replay} side="B" name={opponent} top={top} heroImage={heroImage} runs={runs} />
      <PhaseBoard replay={replay} />
      {replay.buys && <AdvantageChart replay={replay} />}
      {moments.length > 0 && (
        <details>
          <summary>Linha do tempo ({moments.length})</summary>
          <ol className="bt-timeline bt-falls small">
            {moments.map((m, i) => <li key={i} className={m.side}>{Math.round(m.t)} min: {m.text}</li>)}
          </ol>
        </details>
      )}
      <details>
        <summary>
          Torres caídas ({falls.filter((x) => /^T\d$/.test(x.structure)).length})
          {replay.structures.barracks && ` · barracas (${falls.filter((x) => x.structure === "barracks").length})`}
          {replay.structures.ancient && ` · torres do ancient (${falls.filter((x) => /^A\d$/.test(x.structure)).length})`}
        </summary>
        <ol className="bt-falls small">
          {falls.map((x) => (
            <li key={`${x.seq}${x.side}${x.structure}`} className={x.side === "A" ? "bad" : "ok"}>
              {Math.round(x.t)} min ({PHASE_NAME[x.phase]}):{" "}
              {x.structure === "throne"
                ? (x.side === "A" ? "caiu o seu trono" : "caiu o trono do adversário")
                : /^A\d$/.test(x.structure)
                  ? `caiu ${x.side === "A" ? "a sua" : "a"} torre ${x.structure[1]} do ancient${x.side === "A" ? "" : " do adversário"}`
                  : `caiu ${x.side === "A" ? "a sua" : "a"} ${x.structure === "barracks" ? "barraca" : x.structure} (${LANE_NAME[x.lane]})${x.side === "A" ? "" : " do adversário"}`}
            </li>
          ))}
        </ol>
      </details>
    </section>
  );
}
