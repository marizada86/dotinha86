import { useEffect, useMemo, useRef, useState } from "react";
import ReplayBoard from "./ReplayBoard.jsx";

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

const REASON = { throne: "por trono", bar: "por pontos, no tempo", pw: "no poder acumulado", tie_default: "no desempate" };
const PHASE_NAME = { early: "Early", mid: "Mid", late: "Late" };

// Fim de partida: resultado e recompensas (igual nos dois modos de replay).
function Result({ match, actions }) {
  const r = match.rewards;
  if (r.casual) {   // partida de teste (PLAN-DOTA86-011): nada foi creditado; mostra o que uma conta normal ganharia
    const w = r.would_get;
    return (
      <div className={`panel ${match.won ? "ok" : "bad"}`}>
        <h2>{match.won ? "Vitória" : "Derrota"} {REASON[match.reason] ?? ""} <span className="tag warn">Teste</span></h2>
        <span className="muted">
          Partida de teste: nada foi creditado nem gasto.
          {match.mode === "pvp" && " Não conta no ranking, e o defensor não ganha nem perde nada."}
        </span>
        {w && <p className="small">Numa conta normal teria rendido +{w.points} Pontos · +{w.fragments} Fragmentos · +{w.pro_xp} XP por pro-player
          {w.first_clear && ` · 1ª vitória: +${w.first_clear.points} Pontos`}.</p>}
        {actions && <div className="row" style={{ marginTop: 8 }}>{actions}</div>}
      </div>
    );
  }
  return (
    <div className={`panel ${match.won ? "ok" : "bad"}`}>
      <h2>{match.won ? "Vitória" : "Derrota"} {REASON[match.reason] ?? ""} <span className="muted">({PHASE_NAME[match.ended_phase] ?? match.ended_phase})</span></h2>
      {match.mode === "pvp" && (
        <p className="small" style={{ margin: 0 }}>
          {r.rating
            ? <>Ranking: {Math.round(r.rating.before)} → <b>{Math.round(r.rating.after)}</b> ({r.rating.after >= r.rating.before ? "+" : "−"}{Math.abs(Math.round(r.rating.after - r.rating.before))}) · {r.rating.rank}</>
            : "Sem efeito no ranking (bot, fora da faixa ou já 3 vezes hoje contra este jogador)."}
        </p>
      )}
      <span className="muted">
        +{match.rewards.points} Pontos · +{match.rewards.fragments} Fragmentos · +{match.rewards.pro_xp ?? 0} XP por pro-player
        {!match.rewards.full_reward && " · recompensa reduzida (limite diário)"} · {match.rewards.worn_cards.length} itens desgastados
      </span>
      {match.rewards.vip_would_get && (
        <p className="small">Com DOTA86+ esta partida rendia <b>+{match.rewards.vip_would_get.points} Pontos</b> e <b>+{match.rewards.vip_would_get.fragments} Fragmentos</b>. <a href="#/marizetes">Seja DOTA86+</a></p>
      )}
      {match.rewards.vip_trial_days && (
        <p><b>Presente: {match.rewards.vip_trial_days} dias de DOTA86+ de cortesia!</b> Recompensa +50% e limites maiores.</p>
      )}
      {match.rewards.first_clear && (
        <p><b>1ª vitória na etapa!</b> +{match.rewards.first_clear.points} Pontos · +{match.rewards.first_clear.fragments} Fragmentos · próxima etapa liberada</p>
      )}
      {match.rewards.circuit_clear && (
        <p><b>{match.rewards.circuit_clear.circuit} concluído!</b> {match.rewards.circuit_clear.chests} baú(s) abertos · +{match.rewards.circuit_clear.fragments} Fragmentos</p>
      )}
      {actions && <div className="row" style={{ marginTop: 8 }}>{actions}</div>}
    </div>
  );
}

// Partidas novas trazem o resumo estruturado do motor (placar de trunfo); as antigas só o log de texto.
export default function Replay({ match, onDone, actions, selected, onSelect }) {
  const [done, setDone] = useState(false);
  useEffect(() => { setDone(false); }, [match]);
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
