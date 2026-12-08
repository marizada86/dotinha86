import { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import BattleOverlay from "./BattleOverlay.jsx";
import { currentLock, isWatching, subscribe } from "./battleLock.js";
import { dismissMatch, dismissedIds, visibleUnseen } from "./unseen.js";
import "./battle.css";

const MODE = { pve: "Carreira", career: "Carreira", pvp: "Competitivo" };

/**
 * Aviso de batalha não vista: a partida já foi contada no servidor, mas a janela não chegou ao fim (janela ou aba fechada,
 * resposta perdida). Mostra só o adversário, sem o resultado. "Ver resultado" abre a janela no fim; "Assistir" abre do início.
 * Nenhum dos dois trava a tela, e "Dispensar" esconde o aviso neste navegador (a partida continua contada).
 */
export default function UnseenBattles({ player, cat, perks = [] }) {
  const [list, setList] = useState([]);
  const [tick, setTick] = useState(0);
  const [open, setOpen] = useState(null);                   // { match, end }
  const [error, setError] = useState("");
  const quick = perks.includes("replay_fast");

  const load = useCallback(() => {
    api("matches/unseen").then((r) => setList(r.matches ?? []), () => {});
  }, []);

  useEffect(() => {
    if (player == null) { setList([]); return undefined; }
    load();
    const onShow = () => { if (document.visibilityState === "visible") load(); };
    document.addEventListener("visibilitychange", onShow);
    const stop = subscribe(() => setTick((n) => n + 1));    // a trava ou a janela mudaram: filtra de novo
    return () => { document.removeEventListener("visibilitychange", onShow); stop(); };
  }, [player, load]);

  const lock = currentLock();
  const shown = open ? [] : visibleUnseen(list, { dismissed: dismissedIds(player), lockId: lock?.id ?? null, watching: isWatching });
  const first = shown[0];
  void tick;

  const show = async (m, end) => {
    setError("");
    try { setOpen({ match: await api(`matches/${m.id}`), end }); }
    catch (failure) { setError(failure.message); }
  };
  const close = () => { setOpen(null); load(); };
  // um clique some com todas: marca a mais nova no servidor (vale para as anteriores) e esconde já neste navegador
  const dismiss = (all) => {
    for (const m of all) dismissMatch(player, m.id);
    api(`matches/${Math.max(...all.map((m) => m.id))}/seen`, {}).catch(() => {});
    setTick((n) => n + 1);
  };

  return (
    <>
      {first && !lock && (
        <aside className="ub-notice" role="status" data-unseen-battle={first.id}>
          <Glyph id="swords" size={16} />
          <p>
            Você tem uma batalha não vista{shown.length > 1 ? ` (${shown.length})` : ""}: {MODE[first.mode] ?? "Partida"} contra {first.opponent}.
            <span className="small muted"> A partida já está registrada.</span>
          </p>
          <div className="row ub-actions">
            <button type="button" className="primary" onClick={() => show(first, true)}>Ver resultado</button>
            <button type="button" onClick={() => show(first, false)}>Assistir</button>
            <button type="button" className="ghost" onClick={() => dismiss(shown)}>{shown.length > 1 ? "Dispensar todas" : "Dispensar"}</button>
          </div>
          {error && <p className="error" role="alert">{error}</p>}
        </aside>
      )}
      {open && (
        <BattleOverlay match={open.match} cat={cat} startAtEnd={open.end} quick={quick} short={!!open.match.rewards?.repeat} lock={false}
          onFinish={close} onClose={close}
          actions={<button type="button" className="primary" onClick={close}>Continuar</button>} />
      )}
    </>
  );
}
