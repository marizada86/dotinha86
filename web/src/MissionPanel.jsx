import { useEffect, useState } from "react";
import { api } from "./api.js";
import { Glyph } from "./Icons.jsx";

const MISSION_LABELS = {
  participar: ["Participe", "Abra um baú", "loja"],
  preparar: ["Prepare o deck", "Faça uma ação na Oficina", "combate"],
  evoluir: ["Evolua a formação", "Salve uma mudança no deck", "decks"],
};

const STATUS = {
  claimed: "Resgatado",
  closed: "Período encerrado",
  pending_wallet: "Aguardando crédito na carteira",
  link_required: "Vincule a conta Marizverso para registrar o prêmio",
  transition: "O prêmio começa no primeiro mês completo",
};

export default function MissionPanel({ ctx }) {
  const { go, me, refresh } = ctx;
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");
  useEffect(() => {
    let active = true;
    api("missions").then((missions) => { if (active) { setData(missions); setError(""); } },
      (failure) => { if (active) setError(failure.message); });
    return () => { active = false; };
  }, [me]);

  const claim = async (kind, period) => {
    setBusy(period);
    setError("");
    try {
      setData(await api("missions", { kind, period }));
      if (kind === "week") await refresh();
    } catch (failure) {
      setError(failure.message);
    } finally {
      setBusy("");
    }
  };
  if (data && !data.enabled) return null;

  return (
    <section className="panel grid" aria-labelledby="mission-title">
      <h3 id="mission-title" style={{ margin: 0 }}>Missões diárias</h3>
      {error && <p className="error" role="alert">{error}</p>}
      {!data && !error && <p className="small muted" role="status">Carregando missões…</p>}
      {data && <>
        <ul className="mission-list">
          {data.tasks.map((task) => {
            const [title, collector, page] = MISSION_LABELS[task.id];
            return <li key={task.id}>
              <strong>{title}</strong>
              {task.done ? <span className="ok"><Glyph id="shield-ok" size={14} /> Concluída</span> : <div className="row">
                <button type="button" className="ghost small" onClick={() => go("pve")}>
                  Carreira {Math.min(data.matches, task.matches)}/{task.matches}
                </button>
                <span className="small muted">ou</span>
                <button type="button" className="ghost small" onClick={() => go(page)}>{collector}</button>
              </div>}
            </li>;
          })}
        </ul>
        <div className="mission-rewards">
          {["week", "month"].map((kind) => (
            <div key={kind} className="mission-period">
              {data[kind].filter((period, index) => !index || ["claimable", "pending_wallet", "link_required"].includes(period.status))
                .map((period, index) => <div key={period.period} className="grid">
                  <strong>{`${kind === "week" ? "Prêmio semanal" : "Prêmio mensal"}${index ? " anterior" : ""} · ${period.reward} ${kind === "week" ? "Pontos" : "Marizetes"}`}</strong>
                  <span className="small">{period.done}/{period.target} dias completos{period.days_remaining > 0 && ` · ${period.days_remaining} dias contando hoje`}</span>
                  {period.status === "claimable"
                    ? <button type="button" className="small" disabled={Boolean(busy)} onClick={() => claim(kind, period.period)}>
                      {kind === "week" ? "Resgatar Pontos" : "Registrar prêmio mensal"}
                    </button>
                    : STATUS[period.status] && <span className="small muted">{STATUS[period.status]}</span>}
                </div>)}
            </div>
          ))}
        </div>
      </>}
    </section>
  );
}
