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

const dateLabel = (date) => date.split("-").reverse().join("/");
const prizeLabel = ({ chests, fragments, diamonds }) => [
  chests ? `${chests} ${chests === 1 ? "baú" : "baús"}` : null,
  fragments ? `${fragments} Fragmentos` : null,
  diamonds ? `${diamonds} Diamantes` : null,
].filter(Boolean).join(" + ");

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

  const claim = async (kind, period, tier) => {
    setBusy(`${kind}:${period}:${tier ?? ""}`);
    setError("");
    try {
      setData(await api("missions", { kind, period, tier }));
      if (kind !== "month") await refresh();
    } catch (failure) {
      setError(failure.message);
    } finally {
      setBusy("");
    }
  };
  if (data && !data.enabled) return null;
  const [cycle, ...previous] = data?.cycles ?? [];
  const claimable = !data ? 0 : [...[cycle, ...previous].flatMap((item) => item?.rewards ?? []), ...(data.week ?? []), ...(data.month ?? [])]
    .filter((reward) => reward.status === "claimable").length;

  return (
    <div className="grid mission-panel" role="group" aria-labelledby="mission-title">
      <strong id="mission-title">Missões do dia</strong>
      {error && <p className="error" role="alert">{error}</p>}
      {!data && !error && <p className="small muted" role="status">Carregando missões…</p>}
      {data && <>
        <ul className="mission-list">
          {data.tasks.map((task) => {
            const [title, collector, page] = MISSION_LABELS[task.id];
            return <li key={task.id}>
                <span><strong>{title}</strong>{task.reward_fragments && <small className="muted"> · {task.reward_fragments} Fragmentos</small>}</span>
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
        <details className="mission-more" open={claimable > 0 || undefined}>
        <summary>Ciclo e prêmios{claimable > 0 && <span className="tag warn">{claimable} para resgatar</span>}</summary>
        {cycle ? <section className="grid" aria-label="Ciclo de recompensas">
          <strong>Ciclo de 28 dias · reinicia em {dateLabel(cycle.end)}</strong>
          <ol className="mission-list">
            {cycle.weeks.map((week, index) => (
              <li key={week.start}>
                <span>Semana {index + 1} · a partir de {dateLabel(week.start)}</span>
                <span className={week.qualified ? "ok" : week.lost ? "warn" : "muted"}>
                  {week.done}/7 dias{week.qualified ? " · Qualificada" : week.lost ? " · Perdida" : week.done === 5 ? " · Falta 1 dia" : ""}
                </span>
              </li>
            ))}
          </ol>
          {cycle.diamond_lost && <p className="small warn">Uma semana ficou abaixo da meta. Os Diamantes voltam a ficar disponíveis no próximo ciclo.</p>}
          {[cycle, ...previous].map((item) => {
            const rewards = item === cycle ? item.rewards : item.rewards.filter((reward) => reward.status === "claimable");
            return <div key={item.start} className="mission-period">
              <strong>{item === cycle ? "Recompensas do ciclo" : `Prêmios do ciclo de ${dateLabel(item.start)}`}</strong>
              {item !== cycle && item.diamond_lost && <span className="small warn">Ciclo encerrado sem os Diamantes.</span>}
              {rewards.map((reward) => <div className="row" key={reward.tier}>
                <span>{reward.tier}ª semana qualificada · <b>{prizeLabel(reward)}</b></span>
                {reward.status === "claimable" && <button type="button" className="small" disabled={Boolean(busy)}
                  onClick={() => claim("cycle", item.start, reward.tier)}>Resgatar {prizeLabel(reward)}</button>}
                {reward.status === "claimed" && <span className="small ok">Resgatado</span>}
              </div>)}
            </div>;
          })}
          {me.mission_chests > 0 && <a href="#/loja">Abrir baús de missão na Loja ({me.mission_chests})</a>}
          {me.vip_shop?.available > 0 && <a href="#/loja-vip">Usar Diamantes na Loja</a>}
        </section> : data.cycle_start && <p className="small">
          O novo ciclo começa em {dateLabel(data.cycle_start)}. O prêmio mensal atual só pode ser conquistado se o mês encerrar antes da mudança.
        </p>}
        <div className="mission-rewards">
          {["week", "month"].filter((kind) => !cycle || data[kind].some((period) =>
            ["claimable", "pending_wallet", "link_required", "claimed"].includes(period.status))).map((kind) => (
            <div key={kind} className="mission-period">
              {data[kind].filter((period, index) => (index === 0 && !cycle) ||
                ["claimable", "pending_wallet", "link_required", ...(cycle ? ["claimed"] : [])].includes(period.status))
                .map((period, index) => <div key={period.period} className="grid">
                  <strong>{`${kind === "week" ? "Prêmio semanal" : "Prêmio mensal"}${cycle ? " legado" : index ? " anterior" : ""} · ${period.reward} ${period.currency}`}</strong>
                  <span className="small">{period.done}/{period.target} dias completos{period.days_remaining > 0 && ` · ${period.days_remaining} dias contando hoje`}</span>
                  {period.status === "claimable"
                    ? <button type="button" className="small" disabled={Boolean(busy)} onClick={() => claim(kind, period.period)}>
                      {kind === "week" ? "Resgatar Pontos" : period.currency === "Diamantes" ? "Resgatar Diamantes" : "Registrar prêmio mensal"}
                    </button>
                    : STATUS[period.status] && <span className="small muted">{STATUS[period.status]}</span>}
                </div>)}
            </div>
          ))}
        </div>
        </details>
      </>}
    </div>
  );
}
