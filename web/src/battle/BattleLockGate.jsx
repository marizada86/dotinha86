import { useEffect, useLayoutEffect, useState } from "react";
import { createPortal } from "react-dom";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import BattleOverlay from "./BattleOverlay.jsx";
import { clearLock, currentLock, formatWait, isWatching, matchPath, remainingMs, subscribe } from "./battleLock.js";
import "./battle.css";

const tickState = () => ({ lock: currentLock(), now: Date.now(), watching: currentLock() ? isWatching(currentLock().id) : false });

/** Estado da trava para a tela: a trava, a hora e se a janela da batalha está aberta. Re-lê quando algo muda e a cada 250 ms. */
function useBattleLock() {
  const [state, setState] = useState(tickState);
  useEffect(() => {
    const update = () => setState(tickState());
    const stop = subscribe(update);
    const timer = setInterval(update, 250);
    update();
    return () => { stop(); clearInterval(timer); };
  }, []);
  return state;
}

/**
 * Tela travada depois que o jogador fecha a janela de uma partida que já começou (pedido do dono, 2026-12-06). Cobre o
 * app inteiro, mostra o contador do tempo do combate e só libera "Resultado da Partida" quando ele zera. Quem tem a
 * Melhoria Batalha rápida pode "Ir para o resultado" na hora. A partida já está contada no servidor.
 */
export default function BattleLockGate({ cat, perks = [] }) {
  const { lock, now, watching } = useBattleLock();
  const [match, setMatch] = useState(null);
  const [view, setView] = useState(null);                 // null | "result" | "live" (a janela, aberta por aqui)
  const [error, setError] = useState("");
  const quick = perks.includes("replay_fast");
  const waiting = lock ? remainingMs(lock, now) : 0;
  const visible = Boolean(lock) && !watching && !view;

  useEffect(() => {
    if (!lock) { setMatch(null); setView(null); return undefined; }
    if (match?.id === lock.id) return undefined;
    let active = true;
    api(matchPath(lock.id)).then((m) => { if (active) setMatch(m); }, (failure) => {
      if (!active) return;
      setError(failure.message);
      clearLock(lock.id);                                 // a partida não existe mais: não prende o jogador
    });
    return () => { active = false; };
  }, [lock?.id]); // eslint-disable-line react-hooks/exhaustive-deps

  useLayoutEffect(() => {
    if (!visible) return undefined;
    const shell = document.querySelector(".shell");
    const alreadyInert = shell?.inert;
    if (shell) shell.inert = true;
    document.body.classList.add("battle-lock");
    return () => { if (shell) shell.inert = alreadyInert; document.body.classList.remove("battle-lock"); };
  }, [visible]);

  const release = () => { clearLock(lock?.id); setView(null); };
  const share = lock && lock.until > lock.started ? Math.min(100, Math.round(100 * (1 - waiting / (lock.until - lock.started)))) : 100;

  return (
    <>
      {visible && createPortal(
        <div className="bl-gate" role="dialog" aria-modal="true" aria-labelledby="bl-title" data-battle-lock={waiting > 0 ? "waiting" : "ready"}>
          <section className="panel bl-card">
            <h2 id="bl-title"><Glyph id="swords" size={18} /> Batalha em andamento</h2>
            {lock.opponent && <p className="small muted">Você × {lock.opponent}</p>}
            <p className="bl-count" role="timer" aria-label="Tempo para o resultado">{waiting > 0 ? formatWait(waiting) : "Pronto"}</p>
            <div className="bl-track" aria-hidden="true"><i style={{ width: `${share}%` }} /></div>
            <p>A partida já foi registrada. Fechar a janela não a cancela nem encurta a espera: o jogo fica travado até acabar o tempo do combate.</p>
            <p className="sr-only" aria-live="polite">{waiting > 0 ? "" : "Resultado liberado."}</p>
            {error && <p className="error" role="alert">{error}</p>}
            <div className="row bl-actions">
              <button type="button" className="primary" disabled={waiting > 0 || !match} onClick={() => setView("result")}>Resultado da Partida</button>
              {quick
                ? <button type="button" disabled={!match} onClick={() => setView("result")}>Ir para o resultado</button>
                : <button type="button" disabled aria-describedby="bl-quick">Ir para o resultado</button>}
              <button type="button" disabled={!match} onClick={() => setView("live")}>Assistir à batalha</button>
            </div>
            {!quick && <p id="bl-quick" className="small muted">Pular a espera é da Melhoria Batalha rápida (Bancada de Oficina).</p>}
          </section>
        </div>, document.body)}
      {view && match && (
        <BattleOverlay match={match} cat={cat} startAtEnd={view === "result"} quick={quick} short={!!match.rewards?.repeat}
          onFinish={release} onClose={view === "live" ? () => setView(null) : release}
          actions={<button type="button" className="primary" onClick={release}>Continuar</button>} />
      )}
    </>
  );
}
