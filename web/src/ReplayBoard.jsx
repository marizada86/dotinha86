import { useEffect, useMemo, useRef, useState } from "react";
import { Glyph, PosGlyph } from "./Icons.jsx";
import "./replay.css";

// Placar de trunfo (PLAN-DOTA86-001 §5.4, bíblia §7): fases em ordem, um duelo por vez, você à esquerda (verde)
// e o adversário à direita (vermelho). Os números vêm prontos do motor (MatchResult.replay); nada é recalculado.
const PHASE = { early: ["Early", 1], mid: ["Mid", 2], late: ["Late", 3] };
const SHOP = { inicial: "Loja inicial", "fim do early": "Loja do fim do early", late: "Loja do late" };
const STEP_MS = { 1: 900, 2: 420 };

const fmt = (x) => x.toLocaleString("pt-BR", { maximumFractionDigits: 1, minimumFractionDigits: 1 });

function PushMap({ bar, limits, done, reason }) {
  const pct = (v) => `${50 + (v / limits.push) * 50}%`;
  const hg = limits.high_ground;
  return (
    <div className="rb-map" role="img" data-guide="replay.map"
      aria-label={`Barra de push: ${bar >= 0 ? "+" : "−"}${fmt(Math.abs(bar))} ${bar >= 0 ? "rumo ao trono do adversário" : "rumo ao seu trono"}`}>
      <div className="rb-map-ends small">
        <span className="you"><Glyph id="throne" size={14} /> sua base</span>
        <span className="them">trono do adversário <Glyph id="throne" size={14} /></span>
      </div>
      <div className="rb-track">
        <span className="rb-hg left" style={{ left: 0, width: pct(-hg) }} title="High ground: o empurrão rende menos" />
        <span className="rb-hg right" style={{ left: pct(hg), right: 0 }} title="High ground: o empurrão rende menos" />
        <span className="rb-center" />
        <span className={`rb-fill ${bar >= 0 ? "you" : "them"}`}
          style={bar >= 0 ? { left: "50%", width: `${(bar / limits.push) * 50}%` } : { right: "50%", width: `${(-bar / limits.push) * 50}%` }} />
        <span className={`rb-knob ${done && reason === "throne" ? "throne" : ""}`} style={{ left: pct(bar) }} />
      </div>
      <div className="rb-map-ticks small muted">
        <span style={{ left: pct(-hg) }}>high ground</span>
        <span style={{ left: "50%" }}>0</span>
        <span style={{ left: pct(hg) }}>high ground</span>
      </div>
    </div>
  );
}

function Side({ side, pos, heroes, pw, win }) {
  return (
    <div className={`rb-side ${side} ${win ? "won" : ""}`}>
      <div className="rb-heroes">
        {heroes.map((h, i) => (
          <span key={i} className="rb-hero"><PosGlyph pos={pos[i]} size={14} /> {h}</span>
        ))}
      </div>
      <b className="rb-pw">{fmt(pw)}</b>
    </div>
  );
}

// Com `onSelect` (console do playtester, SPEC-012 PT3b), o duelo ganha o botão "Ver conta" e o selecionado,
// destaque.
function DuelRow({ d, selected, onSelect }) {
  const you = d.winner === "A";
  const them = d.winner === "B";
  const key = `${d.phase}:${d.id}`;
  return (
    <li className={`rb-duel ${you ? "you" : them ? "them" : "tie"} ${selected ? "sel" : ""}`} data-duel={key}>
      <Side side="you" pos={d.pos_a} heroes={d.heroes_a} pw={d.pw_a} win={you} />
      <div className="rb-mid">
        <span className="rb-label">{d.label}</span>
        <span className="rb-verdict">
          {you && <><Glyph id="shield-ok" size={14} /> você vence</>}
          {them && <><Glyph id="shield-broken" size={14} /> adversário vence</>}
          {!d.winner && "empate"}
        </span>
        {d.winner && (
          <span className="small muted">
            empurra {fmt(Math.abs(d.push))}{d.gold ? ` · +${d.gold.toLocaleString("pt-BR")} de ouro` : ""}
          </span>
        )}
        {onSelect && (
          <button type="button" className="ghost small rb-pick" aria-pressed={!!selected}
            onClick={() => onSelect(key)}>{selected ? "Conta aberta" : "Ver conta"}</button>
        )}
      </div>
      <Side side="them" pos={d.pos_b} heroes={d.heroes_b} pw={d.pw_b} win={them} />
    </li>
  );
}

function Shops({ shops, name }) {
  const mine = shops.filter((s) => s.side === "A" && s.shop === name);
  if (!mine.length) return null;
  const bought = mine.filter((s) => s.bought.length || s.skipped.length);
  return (
    <details className="rb-shop">
      <summary>
        <Glyph id="coin" size={14} /> {SHOP[name] ?? `Loja ${name}`}: {bought.length ? `${bought.reduce((n, s) => n + s.bought.length, 0)} itens comprados` : "nada comprado"}
      </summary>
      <ul>
        {mine.map((s) => (
          <li key={s.pos} className="small">
            <PosGlyph pos={s.pos} size={14} /> <b>{s.hero}</b>: {s.bought.length ? s.bought.join(", ") : "não compra"}
            {s.skipped.length > 0 && <span className="bad"> · pula quebrado: {s.skipped.join(", ")}</span>}
            <span className="muted"> · sobra {s.left.toLocaleString("pt-BR")}{s.next ? ` · próximo: ${s.next}` : ""}</span>
          </li>
        ))}
      </ul>
    </details>
  );
}

export default function ReplayBoard({ replay, onDone, selected, onSelect }) {
  const flat = useMemo(() => replay.phases.flatMap((ph) => ph.duels.map((d) => ({ ...d, phase: ph.phase }))), [replay]);
  const [step, setStep] = useState(0);
  const [speed, setSpeed] = useState(1);
  const timer = useRef(null);
  const done = step >= flat.length;
  const boxRef = useRef(null);
  const ownPick = useRef(null);       // duelo escolhido aqui mesmo: não rola (o console é que vem à vista)
  const pick = onSelect && ((key) => { if (key !== selected) ownPick.current = key; onSelect(key); });
  // seleção vinda de fora (console): mostra até o duelo e rola até ele
  useEffect(() => {
    if (!selected) return;
    if (ownPick.current === selected) { ownPick.current = null; return; }
    const idx = flat.findIndex((d) => `${d.phase}:${d.id}` === selected);
    if (idx < 0) return;
    setStep((s) => Math.max(s, idx + 1));
    requestAnimationFrame(() => boxRef.current?.querySelector(`[data-duel="${selected}"]`)?.scrollIntoView({ block: "nearest" }));
  }, [selected, flat]);

  useEffect(() => { setStep(0); }, [replay]);
  useEffect(() => {
    clearTimeout(timer.current);
    if (done) { onDone?.(); return undefined; }
    timer.current = setTimeout(() => setStep((s) => s + 1), step === 0 ? 250 : STEP_MS[speed]);
    return () => clearTimeout(timer.current);
  }, [step, speed, done]); // eslint-disable-line react-hooks/exhaustive-deps

  const bar = step === 0 ? 0 : flat[Math.min(step, flat.length) - 1].bar;
  const shown = flat.slice(0, step);
  const preShop = Object.keys(SHOP)[0];
  const afterPhase = { early: "fim do early", mid: "late" };
  return (
    <div className="rb" ref={boxRef}>
      <div className="rb-controls row">
        <span className="small muted" aria-live="polite">
          {done ? "Partida resolvida" : `Duelo ${Math.min(step + 1, flat.length)} de ${flat.length}`}
        </span>
        <span style={{ flex: 1 }} />
        {!done && (
          <>
            <div className="rb-speed" role="group" aria-label="Velocidade">
              {[1, 2].map((v) => (
                <button key={v} className={`small ${speed === v ? "on" : ""}`} aria-pressed={speed === v} onClick={() => setSpeed(v)}>{v}×</button>
              ))}
            </div>
            <button className="small" data-guide="replay.skip" onClick={() => setStep(flat.length)}>Pular</button>
          </>
        )}
        {done && <button className="small" onClick={() => setStep(0)}>Ver de novo</button>}
      </div>

      <PushMap bar={bar} limits={replay.limits} done={done} reason={replay.reason} />

      <Shops shops={replay.shops} name={preShop} />
      {replay.phases.map((ph) => {
        const duels = shown.filter((d) => d.phase === ph.phase);
        if (!duels.length) return null;
        const [label, towers] = PHASE[ph.phase];
        return (
          <section key={ph.phase} className="rb-phase" data-guide="replay.phase">
            <h3 className="rb-phase-title"><Glyph id={`tower-${towers}`} size={16} /> {label}</h3>
            <ol className="rb-duels" data-guide="replay.duels">{duels.map((d) => (
              <DuelRow key={d.id} d={d} onSelect={pick} selected={selected === `${d.phase}:${d.id}`} />
            ))}</ol>
            {duels.length === ph.duels.length && afterPhase[ph.phase] && <Shops shops={replay.shops} name={afterPhase[ph.phase]} />}
          </section>
        );
      })}
    </div>
  );
}
