import { useEffect, useMemo, useRef, useState } from "react";
import { artFor } from "../art.js";
import { Glyph, PosGlyph } from "../Icons.jsx";
import MatchOutcome from "../MatchOutcome.jsx";
import { useGuide } from "../guide/Guide.jsx";
import BattleMap from "./BattleMap.jsx";
import MatchStats from "./MatchStats.jsx";
import { IN_LANE, PHASE_NAME, buildBeats, fmt, frame, heroName, myPurchases, reviewBeat, verdict } from "./timeline.js";
import "./battle.css";

// Batalha ao vivo (SPEC-DOTA86-023): toca o replay versão 2 no minimapa e, no fim, mostra o resultado e a lista
// de confrontos. Usada dentro da janela (BattleOverlay) e, solta na página, para rever pelo histórico.
const TICK_MS = 60;
const SHOP_TITLE = { inicial: "Loja inicial", "fim do early": "Fim do early: farm e loja", late: "Fim do mid: chegam os itens completos" };
const other = (s) => (s === "A" ? "B" : "A");

function Advantage({ bar }) {
  const w = Math.abs(bar) / 2;
  const text = bar === 0 ? "equilibrado" : `${bar > 0 ? "Você" : "Adversário"} na frente: ${fmt(Math.abs(bar), 0)} de 100`;
  return (
    <div className="bt-adv">
      <div className="bt-adv-track" role="img" aria-label={`Vantagem em dano de estruturas: ${text}`}>
        <i className={bar >= 0 ? "you" : "them"} style={{ left: bar >= 0 ? "50%" : `${50 - w}%`, width: `${w}%` }} />
        <b />
      </div>
      <span className="small muted">{text}</span>
    </div>
  );
}

function Team({ replay, side, name, fighting, dead }) {
  return (
    <div className={`bt-team ${side === "A" ? "you" : "them"}`}>
      <b><Glyph id={side === "A" ? "shield-ok" : "shield-broken"} size={14} /> {name}</b>
      <ul>
        {replay.heroes[side].map((h) => {
          const down = dead.has(h.pos);
          const inFight = fighting.has(h.pos);
          return (
            <li key={h.pos} className={`${inFight ? "in" : ""} ${down ? "down" : ""}`}>
              <PosGlyph pos={h.pos} size={13} /> {h.hero}
              {down && <span className="sr-only"> (morto)</span>}
              {inFight && <span className="sr-only"> (nesta luta)</span>}
            </li>
          );
        })}
      </ul>
    </div>
  );
}

function Face({ replay, side, pos, image }) {
  return (
    <span className={`bt-face ${side === "A" ? "you" : "them"}`}>
      {image ? <img src={image} alt="" width="32" height="32" /> : <PosGlyph pos={pos} size={18} />}
      <b>{heroName(replay, side, pos)}</b>
    </span>
  );
}

// Quem matou quem, sobre o mapa, enquanto a luta acontece (PLAN-DOTA86-030). Uma faixa por luta em andamento.
function KillBanner({ replay, kills, heroImage }) {
  return (
    <div className="bt-banner" aria-hidden="true">
      {kills.filter((k) => k.killer).map((k) => (
        <div key={`${k.seq}${k.side}${k.victim}`} className="bt-kill">
          <Face replay={replay} side={k.side} pos={k.killer} image={heroImage?.(k.side, k.killer)} />
          <Glyph id="swords" size={18} />
          <Face replay={replay} side={other(k.side)} pos={k.victim} image={heroImage?.(other(k.side), k.victim)} />
        </div>
      ))}
    </div>
  );
}

function BeatPanel({ replay, beat, view, opponent }) {
  const fighting = (key) => new Set(view.fights.flatMap((f) => f[key]));
  let title = "O confronto";
  if (beat.kind === "shop") title = SHOP_TITLE[beat.shop] ?? "Loja";
  if (beat.kind === "end") title = "O trono caiu";
  if (beat.kind === "fight") {
    const f = view.fights[0];
    title = beat.early ? "Rota contra rota" : `Luta ${f.a.length}x${f.b.length} ${IN_LANE[f.lane]}`;
  }
  let status = "";
  if (beat.kind === "end") status = replay.winner === "A" ? "Você derrubou o trono do adversário." : "O seu trono caiu.";
  else if (beat.kind === "fight") {
    status = !view.applied ? "Luta em andamento…"
      : view.fights.map(verdict).join(" ");
  }
  const purchases = beat.kind === "shop" ? myPurchases(replay, beat.shop) : [];
  return (
    <div className="bt-side">
      <h3>{title}</h3>
      <div className="bt-teams">
        <Team replay={replay} side="A" name="Você" fighting={fighting("a")} dead={view.dead.A} />
        <Team replay={replay} side="B" name={opponent} fighting={fighting("b")} dead={view.dead.B} />
      </div>
      {beat.kind === "shop" && (
        <ul className="bt-feed small">
          {purchases.length ? purchases.map((s) => <li key={s.pos}><b>{s.hero}</b>: {s.bought.join(", ")}</li>)
            : <li className="muted">Você não comprou nada nesta loja.</li>}
        </ul>
      )}
      {beat.kind === "fight" && (
        <ol className="bt-feed small">
          {view.kills.map((k) => (
            <li key={`${k.seq}${k.side}${k.victim}`} className={k.side === "A" ? "you" : "them"}>
              <b>{k.killer ? heroName(replay, k.side, k.killer) : k.side === "A" ? "Você" : "Adversário"}</b> {k.killer ? "matou" : "mata"} <b>{heroName(replay, other(k.side), k.victim)}</b>
              <span className="sr-only"> (abate {k.side === "A" ? "do seu time" : "do adversário"})</span>
            </li>
          ))}
        </ol>
      )}
      <p className="bt-verdict" aria-live="polite">{status}</p>
    </div>
  );
}

function FightList({ replay, current, onPick }) {
  return (
    <details className="bt-list">
      <summary>Todos os confrontos ({replay.events.length})</summary>
      <ol>
        {replay.events.map((f, i) => {
          const kills = (s) => f.kills.filter((k) => k.side === s).length;
          return (
            <li key={f.seq}>
              <button type="button" className={`bt-row ${current === i ? "on" : ""}`} aria-pressed={current === i} onClick={() => onPick(i)}>
                <span className="muted">{PHASE_NAME[f.phase]} · {Math.round(f.t)} min</span>
                <span>{f.a.length}x{f.b.length} {IN_LANE[f.lane]} · abates {kills("A")} × {kills("B")}</span>
                <span className={f.push ? (f.push.side === "A" ? "ok" : "bad") : "muted"}>{verdict(f)}</span>
              </button>
            </li>
          );
        })}
      </ol>
    </details>
  );
}

export default function BattlePlayer({ match, cat, onFinish, actions, extra, startAtEnd = false, summaryOnly = false, controlRef }) {
  const replay = match.replay;
  const beats = useMemo(() => buildBeats(replay), [replay]);
  const last = beats.length - 1;
  const [clock, setClock] = useState(() => (startAtEnd ? { i: last, ms: beats[last].ms } : { i: 0, ms: 0 }));
  const [done, setDone] = useState(startAtEnd);
  const [paused, setPaused] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [look, setLook] = useState(null);          // confronto escolhido na lista, depois do fim
  const [replaying, setReplaying] = useState(false);
  const told = useRef(startAtEnd);
  const result = useRef(null);
  const mapBox = useRef(null);

  // Tutorial da Missão 1 (J2): para no fim da 1ª rodada do early até o balão terminar.
  const guide = useGuide();
  const firstRound = useMemo(() => beats.findIndex((b) => b.kind === "fight"), [beats]);
  const holding = guide?.active === "first-battle" && !startAtEnd;
  const running = (!done || replaying) && !paused;

  useEffect(() => {
    if (!running) return undefined;
    let before = performance.now();
    const timer = setInterval(() => {
      const now = performance.now();
      const delta = document.hidden ? 0 : Math.min(now - before, 250) * speed;      // aba escondida pausa
      before = now;
      if (!delta) return;
      setClock((c) => {
        const ms = c.ms + delta;
        if (ms < beats[c.i].ms) return { i: c.i, ms };
        if (c.i === last || (holding && c.i === firstRound)) return { i: c.i, ms: beats[c.i].ms };
        return { i: c.i + 1, ms: 0 };
      });
    }, TICK_MS);
    return () => clearInterval(timer);
  }, [running, speed, holding, beats, firstRound, last]);

  const finish = () => {
    setDone(true);
    setReplaying(false);
    setClock({ i: last, ms: beats[last].ms });
    if (!told.current) { told.current = true; onFinish?.(); }
  };
  useEffect(() => { if (clock.i === last && clock.ms >= beats[last].ms && (!done || replaying)) finish(); }, [clock]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { if (done && !replaying && !startAtEnd) result.current?.focus({ preventScroll: false }); }, [done, replaying]); // eslint-disable-line react-hooks/exhaustive-deps
  if (controlRef) controlRef.current = { done, skip: finish };

  const again = () => { setLook(null); setPaused(false); setReplaying(true); setClock({ i: 0, ms: 0 }); };
  const pick = (i) => {
    setLook(i);
    setReplaying(false);
    requestAnimationFrame(() => mapBox.current?.scrollIntoView({ block: "nearest" }));
  };

  const beat = look === null ? beats[clock.i] : reviewBeat(look);
  const view = frame(replay, beat, look === null ? clock.ms / beats[clock.i].ms : 1);
  const playing = !done || replaying;
  // pelo histórico (summaryOnly) a tela abre no resumo; o mapa só aparece se o jogador pedir
  const showMap = !summaryOnly || replaying || look !== null;
  const heroImage = cat && ((side, pos) => {
    const hero = replay.heroes[side].find((h) => h.pos === pos);
    return hero ? artFor(cat, { kind: "hero", card_id: hero.id }).image?.src : null;
  });

  return (
    <div className="bt" data-guide-engine="fights">
      <div className="bt-top" data-guide="replay.phase">
        <span className="bt-vs"><b className="ok">Você</b> × <b className="bad">{match.opponent}</b></span>
        <span className="bt-clock">{PHASE_NAME[view.phase]} · {Math.round(view.t)} min</span>
      </div>

      {done && !replaying && (
        <div ref={result} tabIndex={-1} className="bt-result">
          <MatchOutcome match={match} actions={actions} />
          {extra}
          <MatchStats replay={replay} opponent={match.opponent} heroImage={heroImage} />
        </div>
      )}

      {showMap && (<>
      <Advantage bar={view.bar} />
      <div className="bt-main" ref={mapBox}>
        <div className="bt-mapbox" data-guide="replay.map">
          <BattleMap structures={replay.structures} lanes={replay.lanes} view={view} heroImage={heroImage} />
          {beat.kind === "fight" && <KillBanner replay={replay} kills={view.latest} heroImage={heroImage} />}
        </div>
        <BeatPanel replay={replay} beat={beat} view={view} opponent={match.opponent} />
      </div>
      </>)}

      <div className="bt-controls">
        {playing ? (
          <>
            <button type="button" className="small" onClick={() => setPaused((p) => !p)}>{paused ? "Continuar" : "Pausar"}</button>
            <div className="bt-speed" role="group" aria-label="Velocidade">
              {[1, 2].map((v) => (
                <button key={v} type="button" className={`small ${speed === v ? "on" : ""}`} aria-pressed={speed === v} onClick={() => setSpeed(v)}>{v}×</button>
              ))}
            </div>
            <button type="button" className="small bt-skip" data-guide="replay.skip" onClick={finish}>Ir para o resultado</button>
          </>
        ) : (
          <button type="button" className="small" onClick={again}>{summaryOnly ? "Ver a batalha" : "Ver a batalha de novo"}</button>
        )}
        <span className="small muted bt-seed">seed {match.seed}</span>
      </div>

      {done && !replaying && <FightList replay={replay} current={look} onPick={pick} />}
    </div>
  );
}
