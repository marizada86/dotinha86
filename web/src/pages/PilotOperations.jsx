import { useEffect, useState } from "react";
import { api } from "../api.js";
import "./moderation.css";

const labels = { waiting: "Aguardando execução", ok: "Em dia", late: "Atrasada", failed: "Falhou" };
const date = new Intl.DateTimeFormat("pt-BR", { dateStyle: "short", timeStyle: "medium" });

export default function PilotOperations({ ctx }) {
  return <section aria-labelledby="pilot-operations-title">
    <h1 id="pilot-operations-title">Operação do piloto</h1>
    {ctx.me.pilot_operations ? <OperationsStatus /> : <p role="alert">Você não tem acesso à operação do piloto.</p>}
  </section>;
}

function OperationsStatus() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    let timer;
    async function read() {
      try {
        const result = await api("pilot/operations");
        if (!active) return;
        setData(result);
        setError("");
      } catch (problem) {
        if (!active) return;
        setData(null);
        setError(problem.message);
        if (problem.status === 401 || problem.status === 403) return;
      }
      timer = setTimeout(read, 10000);
    }
    void read();
    return () => { active = false; clearTimeout(timer); };
  }, []);

  if (error) return <p role="alert" className="bad">{error}</p>;
  if (!data) return <p role="status">Carregando operação…</p>;
  const market = data.tasks.market_settlement;
  const chat = data.tasks.chat_purge;
  return <div className="moderation-layout">
    <Task title="Liquidação de leilões" task={market}>
      <p>Leilões vencidos aguardando liquidação <strong>{data.overdue_auctions}</strong></p>
      {market.last_success && <p>Encerrados na última execução bem-sucedida <strong>{market.result.settled}</strong></p>}
    </Task>
    <Task title="Expurgo diário do Chat" task={chat}>
      {chat.last_success && <p>Removidos na última execução bem-sucedida: {chat.result.messages} mensagens, {chat.result.reports} denúncias e {chat.result.logs} registros de moderação.</p>}
    </Task>
  </div>;
}

function Task({ title, task, children }) {
  return <section className="panel moderation-card" aria-label={title}>
    <h2>{title}</h2>
    <p><strong className={task.status === "failed" || task.status === "late" ? "bad" : undefined}>{labels[task.status]}</strong></p>
    <div>
      <Timestamp label="Última tentativa" value={task.last_attempt} />
      <Timestamp label="Último sucesso" value={task.last_success} />
      {task.last_failure && <Timestamp label="Última falha" value={task.last_failure} />}
    </div>
    {children}
  </section>;
}

function Timestamp({ label, value }) {
  return <p>{label} {value ? <time dateTime={value}>{date.format(new Date(value))}</time> : "—"}</p>;
}
