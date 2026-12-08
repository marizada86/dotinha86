import { useEffect, useRef } from "react";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { useGuide } from "../guide/Guide.jsx";
import BattlePlayer from "./BattlePlayer.jsx";
import { clearLock, lockPlayer, setWatching, startLock } from "./battleLock.js";
import { dismissMatch } from "./unseen.js";
import { playbackMs } from "./timeline.js";

// Janela da batalha (SPEC-DOTA86-023), no padrão da abertura de baú: sobreposição com foco preso, sem
// <dialog showModal> (cobriria o holofote do Guia). Clicar fora não fecha. Esc: vai ao resultado; de novo, fecha.
// Com o balão do Guia na tela, o teclado é dele.
// `quick`: o jogador tem a Melhoria Batalha rápida; `short`: etapa já vencida (SPEC-DOTA86-045).
// `lock = false`: rever uma batalha sem travar a tela (botão "Ver batalha" de uma partida que já foi vista).
export default function BattleOverlay({ match, cat, onFinish, onClose, actions, extra, startAtEnd, quick = false, short = false, lock = true }) {
  const root = useRef(null);
  const control = useRef(null);
  const guide = useGuide();

  // A partida já vale no servidor. Ao começar a ver ao vivo, a tela passa a ficar travada pelo tempo do combate se a janela
  // for fechada antes do fim (battleLock.js). Rever o resultado, partida de teste e o tour do Guia não travam.
  useEffect(() => {
    setWatching(match.id, true);
    if (lock && !startAtEnd && !match.casual && !guide?.active) startLock({ id: match.id, opponent: match.opponent, ms: playbackMs(match.replay, short) });
    return () => setWatching(match.id, false);
  }, [match.id]); // eslint-disable-line react-hooks/exhaustive-deps
  // Quem já viu o resultado (batalha até o fim, pulada ou aberta no fim) não recebe o aviso de "batalha não vista".
  const seen = () => {
    if (typeof match.id !== "number" || lockPlayer() == null) return;
    dismissMatch(lockPlayer(), match.id);
    api(`matches/${match.id}/seen`, {}).catch(() => {});
  };
  useEffect(() => { if (startAtEnd) seen(); }, [match.id, startAtEnd]); // eslint-disable-line react-hooks/exhaustive-deps
  const finished = () => { seen(); clearLock(match.id); onFinish?.(); };

  useEffect(() => {
    const back = document.activeElement;
    document.body.classList.add("battle-lock");
    if (!document.querySelector(".guide-balloon")) root.current?.focus({ preventScroll: true });
    return () => {
      document.body.classList.remove("battle-lock");
      // o botão que abriu fica desabilitado enquanto a partida é jogada e perde o foco: volta ao botão principal
      setTimeout(() => {
        const target = back && back !== document.body && back.isConnected ? back : document.querySelector("main button.primary:not([disabled])");
        target?.focus({ preventScroll: true });
      }, 0);
    };
  }, []);
  // outra partida na mesma janela ("Jogar de novo"): o foco volta para a janela
  useEffect(() => {
    if (!document.querySelector(".guide-balloon")) root.current?.focus({ preventScroll: true });
    if (root.current) root.current.querySelector(".bt-body").scrollTop = 0;
  }, [match.id]);

  const onKey = (e) => {
    if (document.querySelector(".guide-layer")) return;
    if (e.key === "Escape") {
      e.preventDefault();
      e.stopPropagation();
      if (e.repeat) return;
      // sem a Melhoria, Esc não pula: fecha (fechar sempre pode, e o resultado aparece na página)
      if (control.current && !control.current.done && !control.current.blocked) control.current.skip(); else onClose();
      return;
    }
    if (e.key !== "Tab") return;
    const f = [...root.current.querySelectorAll("button:not([disabled]), [href], summary, select, input")].filter((n) => n.offsetParent);
    if (!f.length) return;
    const first = f[0], end = f[f.length - 1];
    if (e.shiftKey && (document.activeElement === first || document.activeElement === root.current)) { e.preventDefault(); end.focus(); }
    else if (!e.shiftKey && document.activeElement === end) { e.preventDefault(); first.focus(); }
  };

  return (
    <div ref={root} className="bt-ov" role="dialog" aria-modal="true" aria-label={`Batalha contra ${match.opponent}`} tabIndex={-1} onKeyDown={onKey}>
      <section className="panel bt-panel">
        <header className="bt-head">
          <h3>Batalha</h3>
          <button type="button" className="ghost bt-x" onClick={onClose} aria-label="Fechar"><Glyph id="close" size={18} /></button>
        </header>
        <div className="bt-body">
          <BattlePlayer key={match.id} match={match} cat={cat} onFinish={finished} actions={actions} extra={extra}
            startAtEnd={startAtEnd} controlRef={control} modalResult onCloseAll={onClose} locked={!quick} short={short}
            onWatched={() => { if (typeof match.id === "number") api(`matches/${match.id}/watched`, {}).catch(() => {}); }} />
        </div>
      </section>
    </div>
  );
}
