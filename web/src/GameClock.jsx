import { useEffect, useRef, useState } from "react";
import { Glyph } from "./Icons.jsx";
import { useDismissOutside } from "./ui.jsx";
import { ITEMS, barMarks, dayFraction, hourText, hoursOf, itemNames, laterNames, laterText, nextBoundary, serverNow, timeText, upcoming, waitText } from "./clock.js";
import { currentLock } from "./battle/battleLock.js";
import "./clock.css";

const TICK = 30000;

/** Relê `me` quando um horário vira, em qualquer tela, e ao voltar para a aba depois da virada. */
export function useClockRefresh(clock, reload) {
  useEffect(() => {
    if (!clock) return undefined;
    const boundary = nextBoundary(clock);
    let timer;
    const check = () => {
      clearTimeout(timer);
      const wait = boundary - serverNow(clock) + 1000;
      if (wait > 0) timer = setTimeout(check, wait);
      else if (currentLock()) timer = setTimeout(check, TICK);    // durante a batalha, não adianta o resultado no topo
      else reload();
    };
    check();
    const onVisible = () => { if (document.visibilityState === "visible") check(); };
    document.addEventListener("visibilitychange", onVisible);
    return () => { clearTimeout(timer); document.removeEventListener("visibilitychange", onVisible); };
  }, [clock, reload]);
}

/** Botão do topo (PLAN-DOTA86-065 §9): mostra o próximo horário e desce a barra do relógio em qualquer tela. */
export function ClockMenu({ clock, page }) {
  const [open, setOpen] = useState(false);
  const [, setTick] = useState(0);
  const button = useRef(null);
  const drop = useRef(null);
  useEffect(() => {
    const timer = setInterval(() => setTick((n) => n + 1), TICK);
    return () => clearInterval(timer);
  }, []);
  useEffect(() => { setOpen(false); }, [page]);
  useEffect(() => {
    if (!open) return undefined;
    setTick((n) => n + 1);                     // abre já com a hora de agora
    const onKey = (e) => {
      if (e.key !== "Escape") return;
      setOpen(false);
      button.current?.focus();
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open]);
  useDismissOutside(open, () => setOpen(false), drop, ".clock-toggle");
  if (!clock) return null;
  const now = serverNow(clock);
  const next = upcoming(clock, now)[0];
  const label = next ? `Relógio do jogo. Próximo reset às ${hourText(next.at)}` : "Relógio do jogo";

  return (
    <>
      <button type="button" ref={button} className={`clock-toggle ${open ? "on" : ""}`} aria-controls="relogio" aria-expanded={open}
        aria-label={label} title={label} onClick={() => setOpen((v) => !v)}>
        <Glyph id="clock" size={16} /> <span className="top-word">{next ? hourText(next.at) : "Relógio"}</span>
      </button>
      <div id="relogio" ref={drop} className="clock-drop" hidden={!open}>
        {open && <GameClock clock={clock} now={now} />}
      </div>
    </>
  );
}

/** A barra: o dia de Brasília preenchido até agora, com os horários de reset. */
function GameClock({ clock, now }) {
  const marks = barMarks(clock, now);
  const rows = upcoming(clock, now);
  const rhythms = Object.keys(ITEMS).filter((id) => clock.marks.some((m) => m.items.includes(id)));

  return (
    <section className="game-clock" aria-labelledby="clock-title">
      <div className="clock-head">
        <h3 id="clock-title">Relógio do jogo</h3>
        <span className="small muted">Horário de Brasília · agora <b>{timeText(now)}</b></span>
      </div>
      {/* o desenho repete o que a lista abaixo diz em texto */}
      <div className="clock-bar" aria-hidden="true">
        <div className="clock-track">
          <div className="clock-fill" style={{ width: `${dayFraction(clock, now) * 100}%` }} />
          {marks.slice(1, -1).map((m) => <i key={m.at} className="clock-tick" style={{ left: `${m.pos * 100}%` }} />)}
        </div>
        <div className="clock-labels">
          {marks.map((m) => (
            <span key={m.at} className={`${m.passed ? "passed" : ""} ${m.next ? "next" : ""}`} style={{ left: `${m.pos * 100}%` }}>{m.label}</span>
          ))}
        </div>
      </div>
      <ul className="clock-list">
        {rows.map((row, index) => (
          <li key={row.at} className={index === 0 ? "next" : undefined}>
            <b className="clock-hour">{hourText(row.at)}</b>
            <span>{itemNames(row.items)}</span>
            <span className="clock-wait">{waitText(row.at, now)}</span>
          </li>
        ))}
      </ul>
      {clock.later.length > 0 && (
        <ul className="clock-later small muted" aria-label="Mais longe">
          {clock.later.map((entry) => <li key={entry.at}>{laterNames(entry.items)}: {laterText(clock, entry.at)}</li>)}
        </ul>
      )}
      <details className="small">
        <summary>Tudo o que reseta</summary>
        <dl className="clock-all">
          {rhythms.map((id) => (
            <div key={id}>
              <dt>{ITEMS[id][0]} · {hoursOf(clock, id)}</dt>
              <dd className="muted">{ITEMS[id][1]}</dd>
            </div>
          ))}
        </dl>
      </details>
    </section>
  );
}
