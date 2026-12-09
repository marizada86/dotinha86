import { PosGlyph } from "../Icons.jsx";
import { LANE_NAME, PHASE_NAME, fmt, heroName } from "./timeline.js";

// Resumo da partida (PLAN-DOTA86-030): destaque de dano, tabela dos 10 heróis e as torres que caíram.
// Tudo vem do replay; partida gravada sem as estatísticas não mostra o resumo.
const int = (x) => Number(x).toLocaleString("pt-BR");

function Table({ replay, side, name, top, heroImage }) {
  const economy = Boolean(replay.buys);          // combate novo: nível e last hits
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
        </tr>
      </thead>
      <tbody>
        {replay.stats[side].map((r) => {
          const image = heroImage?.(side, r.pos);
          return (
            <tr key={r.pos} className={top.side === side && top.pos === r.pos ? "bt-best" : ""}>
              <td>
                {image ? <img src={image} alt="" width="24" height="24" /> : <PosGlyph pos={r.pos} size={14} />} {heroName(replay, side, r.pos)}
              </td>
              <td>{r.kills}/{r.deaths}/{r.assists}</td>
              <td>{int(r.hero_damage)}</td>
              <td>{fmt(r.tower_damage)}</td>
              <td>{int(r.gold)}</td>
              {economy && <td>{r.level}</td>}
              {economy && <td>{r.lh}</td>}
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
  const falls = replay.events.flatMap((f) => f.fell.map((x) => ({ ...x, t: f.t, phase: f.phase, seq: f.seq })));
  return (
    <section className="bt-stats" aria-label="Resumo da partida">
      <h3>Resumo da partida</h3>
      <p>
        Maior dano: <b>{heroName(replay, top.side, top.pos)}</b> ({top.side === "A" ? "seu time" : "adversário"}),
        {" "}{int(top.hero_damage)} de dano, {top.kills}/{top.deaths}/{top.assists}.
      </p>
      <Table replay={replay} side="A" name="Você" top={top} heroImage={heroImage} />
      <Table replay={replay} side="B" name={opponent} top={top} heroImage={heroImage} />
      <details>
        <summary>
          Torres caídas ({falls.filter((x) => x.structure !== "throne" && x.structure !== "barracks").length})
          {replay.structures.barracks && ` · barracas (${falls.filter((x) => x.structure === "barracks").length})`}
        </summary>
        <ol className="bt-falls small">
          {falls.map((x) => (
            <li key={`${x.seq}${x.side}${x.structure}`} className={x.side === "A" ? "bad" : "ok"}>
              {Math.round(x.t)} min ({PHASE_NAME[x.phase]}):{" "}
              {x.structure === "throne"
                ? (x.side === "A" ? "caiu o seu trono" : "caiu o trono do adversário")
                : `caiu ${x.side === "A" ? "a sua" : "a"} ${x.structure === "barracks" ? "barraca" : x.structure} (${LANE_NAME[x.lane]})${x.side === "A" ? "" : " do adversário"}`}
            </li>
          ))}
        </ol>
      </details>
    </section>
  );
}
