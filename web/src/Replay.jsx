import { useEffect, useMemo, useRef, useState } from "react";
import ReplayBoard from "./ReplayBoard.jsx";
import BattlePlayer from "./battle/BattlePlayer.jsx";
import Result from "./MatchOutcome.jsx";

// Replay da partida a partir do log do motor: lojas, duelos por fase e a barra de push.
// Positivo = rumo à base do adversário (você é o lado A).
function parse(log) {
  return log.map((line) => {
    const shop = line.startsWith("[LOJA");
    const phase = line.match(/^\[(EARLY|MID|LATE)\]/)?.[1];
    const bar = Number(line.match(/barra ([+-]?\d+(?:\.\d+)?)/)?.[1] ?? NaN);
    const win = /→ A empurra/.test(line) ? "win" : /→ B empurra/.test(line) ? "lose" : "";
    const ownShop = shop && / A pos\d /.test(line);
    return { line, shop, ownShop, phase, bar, win, throne: line.includes("TRONO") };
  });
}

function TextReplay({ match, onDone, actions }) {
  const events = useMemo(() => parse(match.log), [match]);
  const [step, setStep] = useState(0);
  const [showShops, setShowShops] = useState(false);
  const timer = useRef(null);

  useEffect(() => {
    setStep(0);
    clearInterval(timer.current);
    timer.current = setInterval(() => setStep((s) => {
      if (s >= events.length) { clearInterval(timer.current); return s; }
      return s + 1;
    }), 140);
    return () => clearInterval(timer.current);
  }, [events]);

  const seen = events.slice(0, step);
  const lastBar = [...seen].reverse().find((e) => !Number.isNaN(e.bar))?.bar ?? 0;
  const done = step >= events.length;
  useEffect(() => { if (done) onDone?.(); }, [done]); // eslint-disable-line react-hooks/exhaustive-deps
  const visible = seen.filter((e) => !e.shop || (showShops && e.ownShop));
  const pct = (v) => `${50 + v / 2}%`;
  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <span>vs <b>{match.opponent}</b> · seed {match.seed}</span>
        <div className="row">
          <label className="small"><input type="checkbox" checked={showShops} onChange={(e) => setShowShops(e.target.checked)} /> mostrar suas lojas</label>
          {!done && <button onClick={() => { clearInterval(timer.current); setStep(events.length); }}>Pular</button>}
        </div>
      </div>
      <div>
        <div className="row small muted" style={{ justifyContent: "space-between" }}><span>sua base</span><span>base do adversário</span></div>
        <div className="push">
          <span className="mid" />
          <span className="hg" style={{ left: pct(-50) }} />
          <span className="hg" style={{ left: pct(50) }} />
          <span className="knob" style={{ left: pct(lastBar) }} />
        </div>
      </div>
      {done && <Result match={match} actions={actions} />}
      <div className="events">
        {visible.map((e, i) => (
          <div key={i} className={`event ${e.shop ? "shop" : "duel"} ${e.win}`}>
            {e.phase && <span className="phase-tag">{e.phase}</span>}
            {e.line.replace(/^\[(EARLY|MID|LATE)\]\s*/, "")}
          </div>
        ))}
      </div>
    </div>
  );
}

// Partidas novas trazem o resumo estruturado do motor (placar de trunfo); as antigas só o log de texto.
export default function Replay({ match, cat, onDone, actions, selected, onSelect, summary }) {
  const [done, setDone] = useState(false);
  useEffect(() => { setDone(false); }, [match]);
  // versão 2: partida por lutas, no minimapa (SPEC-DOTA86-023)
  if (match.replay?.version === 2) return <BattlePlayer key={match.id} match={match} cat={cat} onFinish={onDone} actions={actions} startAtEnd={summary} summaryOnly={summary} />;
  if (match.replay?.version !== 1) return <TextReplay match={match} onDone={onDone} actions={actions} />;
  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <span><b className="ok">Você</b> × <b className="bad">{match.opponent}</b></span>
        <span className="small muted">seed {match.seed}</span>
      </div>
      <ReplayBoard replay={match.replay} selected={selected} onSelect={onSelect} onDone={() => { setDone(true); onDone?.(); }} />
      {done && <Result match={match} actions={actions} />}
      <details className="small replay-log">
        <summary className="muted">Detalhes da partida (log do motor)</summary>
        <div className="events" style={{ marginTop: 8 }}>
          {match.log.map((line, i) => <div key={i} className="event">{line}</div>)}
        </div>
      </details>
    </div>
  );
}
