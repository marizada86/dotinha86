import { useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import { useConfirm } from "../ui.jsx";
import "./moderation.css";

const STATUSES = { pending: "Pendentes", dismissed: "Dispensadas", resolved: "Resolvidas" };
const DECISIONS = { dismiss: "Denúncia dispensada", hide: "Mensagem ocultada" };
const date = new Intl.DateTimeFormat("pt-BR", { dateStyle: "short", timeStyle: "short" });
const formatDate = (value) => date.format(new Date(value));

export default function Moderation({ ctx }) {
  return (
    <section className="moderation" aria-labelledby="moderation-title">
      <h1 id="moderation-title">Moderação</h1>
      {ctx.me.moderation?.view
        ? <ReportQueue canReview={ctx.me.moderation.review} />
        : <p role="alert">Você não tem acesso à moderação.</p>}
    </section>
  );
}

function ReportQueue({ canReview }) {
  const [status, setStatus] = useState("pending");
  const [page, setPage] = useState(1);
  const [queue, setQueue] = useState(null);
  const [queueError, setQueueError] = useState("");
  const [revision, setRevision] = useState(0);
  const [selected, setSelected] = useState(null);

  function refreshQueue() {
    setRevision((previous) => previous + 1);
  }

  useEffect(() => {
    let current = true;
    setQueue(null);
    setQueueError("");
    api(`moderation/reports?status=${status}&page=${page}`).then(
      (result) => { if (current) setQueue(result); },
      (error) => { if (current) setQueueError(error.message); },
    );
    return () => { current = false; };
  }, [status, page, revision]);

  return (
    <div className="moderation-layout">
      <section className="panel moderation-card" aria-labelledby="report-queue-title">
        <div className="moderation-toolbar">
          <h2 id="report-queue-title">Denúncias</h2>
          <button type="button" onClick={refreshQueue}>Atualizar fila</button>
        </div>
        <label>Status <select value={status} onChange={(event) => {
          setStatus(event.target.value);
          setPage(1);
          setSelected(null);
        }}>
          {Object.entries(STATUSES).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select></label>
        {queueError && <p role="alert" className="bad">{queueError}</p>}
        {!queue && !queueError && <p role="status">Carregando denúncias…</p>}
        {queue?.total === 0 && <p role="status">Nenhuma denúncia neste status.</p>}
        {!!queue?.total && <>
          <ul className="moderation-list">
            {queue.reports.map((report) => <li key={report.id}>
              <button type="button" aria-pressed={report.id === selected} onClick={() => setSelected(report.id)}>
                <strong>#{report.id} · {report.category}</strong>
                <time dateTime={report.created}>{formatDate(report.created)}</time>
              </button>
            </li>)}
          </ul>
          {queue.pages > 1 && <nav className="moderation-toolbar" aria-label="Páginas de denúncias">
            <button type="button" disabled={queue.page <= 1} onClick={() => setPage(queue.page - 1)}>Anterior</button>
            <span>{queue.page} de {queue.pages}</span>
            <button type="button" disabled={queue.page >= queue.pages} onClick={() => setPage(queue.page + 1)}>Próxima</button>
          </nav>}
        </>}
      </section>
      {selected !== null && <CaseReview key={selected} id={selected} canReview={canReview} onChange={refreshQueue} />}
    </div>
  );
}

function CaseReview({ id, canReview, onChange }) {
  const path = `moderation/reports/${id}`;
  const confirm = useConfirm();
  const heading = useRef(null);
  const [report, setReport] = useState(null);
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    heading.current?.focus();
    let current = true;
    api(path).then(
      (result) => { if (current) setReport(result); },
      (problem) => { if (current) setError(problem.message); },
    );
    return () => { current = false; };
  }, [path]);

  async function review(event) {
    event.preventDefault();
    const action = event.nativeEvent.submitter?.value;
    if (!action || busy || !reason.trim()) return;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      if (action === "hide" && !await confirm({ title: "Ocultar mensagem?", danger: true,
        confirmLabel: "Ocultar mensagem", body: <p>O texto será removido do Chat e das citações.</p> })) return;
      setReport(await api(`${path}/review`, { action, reason: reason.trim() }));
      setNotice(`${DECISIONS[action]}.`);
      setReason("");
      onChange();
    } catch (problem) {
      setError(problem.message);
      if (problem.status === 409 || (problem.status === 400 && action === "hide")) {
        try { setReport(await api(path)); } catch (refreshError) { setError(refreshError.message); }
        onChange();
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="panel moderation-card" aria-labelledby="case-title" aria-busy={busy}>
      <h2 id="case-title" ref={heading} tabIndex={-1}>Denúncia #{id}</h2>
      {error && <p role="alert" className="bad">{error}</p>}
      {notice && <p role="status">{notice}</p>}
      {!report && !error && <p role="status">Carregando denúncia…</p>}
      {report && <>
        <p>{report.category} · {STATUSES[report.status]} · <time dateTime={report.created}>{formatDate(report.created)}</time></p>
        {report.content ? <blockquote>{report.content}</blockquote> : <p className="muted">Conteúdo indisponível.</p>}
        {canReview && report.status === "pending" && <form onSubmit={review} className="moderation-card">
          <label htmlFor="review-reason">Motivo da decisão</label>
          <textarea id="review-reason" value={reason} onChange={(event) => setReason(event.target.value)}
            required maxLength={200} rows={3} disabled={busy} />
          <div className="moderation-toolbar">
            <button type="submit" value="dismiss" disabled={busy || !reason.trim()}>Dispensar denúncia</button>
            <button type="submit" value="hide" disabled={busy || !reason.trim() || !report.content}>Ocultar mensagem</button>
          </div>
        </form>}
        <h3>Histórico</h3>
        {report.history.length === 0 ? <p className="muted">Nenhuma decisão registrada.</p> : <ul className="moderation-list">
          {report.history.map((entry) => <li key={entry.id}>
            <strong>{DECISIONS[entry.action]}</strong>
            <p>{entry.reason}</p>
            <small>{entry.actor} · <time dateTime={entry.created}>{formatDate(entry.created)}</time></small>
          </li>)}
        </ul>}
      </>}
    </section>
  );
}
