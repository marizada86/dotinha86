import { useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import { useConfirm } from "../ui.jsx";
import "./moderation.css";

const ROLE_NAMES = { admin: "Admin", moderator: "Moderador", operator: "Operador", playtester: "Playtester",
  moderation_view: "Leitura de denúncias" };
const date = new Intl.DateTimeFormat("pt-BR", { dateStyle: "short", timeStyle: "short" });
const roleNames = (roles) => roles.map((role) => ROLE_NAMES[role]).join(", ") || "Jogador";

export default function PanelAccounts({ ctx }) {
  return <section aria-labelledby="panel-accounts-title">
    <h1 id="panel-accounts-title">Contas</h1>
    {ctx.me.manage_panel_accounts ? <Accounts /> : <p role="alert">Você não tem acesso à gestão de contas.</p>}
  </section>;
}

function Accounts() {
  const [input, setInput] = useState("");
  const [query, setQuery] = useState({ search: "", page: 1 });
  const [results, setResults] = useState(null);
  const [error, setError] = useState("");
  const [selection, setSelection] = useState(null);

  useEffect(() => {
    let current = true;
    setResults(null);
    setError("");
    api(`panel/accounts?q=${encodeURIComponent(query.search)}&page=${query.page}`).then(
      (data) => { if (current) setResults(data); },
      (problem) => { if (current) setError(problem.message); },
    );
    return () => { current = false; };
  }, [query]);

  return <div className="moderation-layout">
    <section className="panel moderation-card" aria-label="Buscar contas">
      <form className="moderation-card" onSubmit={(event) => {
        event.preventDefault();
        setSelection(null);
        setQuery({ search: input.trim(), page: 1 });
      }}>
        <label htmlFor="panel-account-search">Nick ou ID da conta</label>
        <div className="moderation-toolbar">
          <input id="panel-account-search" maxLength={40} value={input} onChange={(event) => setInput(event.target.value)} />
          <button type="submit">Buscar</button>
        </div>
      </form>
      {error && <p role="alert" className="bad">{error}</p>}
      {!results && !error && <p role="status">Carregando contas…</p>}
      {results?.accounts.length === 0 && <p role="status">Nenhuma conta encontrada.</p>}
      {!!results?.accounts.length && <ul className="moderation-list">
        {results.accounts.map((account) => <li key={account.id}>
          <button type="button" aria-pressed={selection === account.id} onClick={() => setSelection(account.id)}>
            <strong>{account.nick}</strong><small>ID {account.id}</small>
          </button>
        </li>)}
      </ul>}
      {results?.pages > 1 && <nav className="moderation-toolbar" aria-label="Páginas de contas">
        <button type="button" disabled={results.page <= 1} onClick={() => setQuery({ ...query, page: results.page - 1 })}>Anterior</button>
        <span>{results.page} de {results.pages}</span>
        <button type="button" disabled={results.page >= results.pages} onClick={() => setQuery({ ...query, page: results.page + 1 })}>Próxima</button>
      </nav>}
    </section>
    {selection !== null && <AccountEditor key={selection} id={selection} />}
  </div>;
}

function AccountEditor({ id }) {
  const path = `panel/accounts/${id}`;
  const confirm = useConfirm();
  const title = useRef(null);
  const [account, setAccount] = useState(null);
  const [roles, setRoles] = useState([]);
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  function show(data) {
    setAccount(data);
    setRoles(data.roles);
  }

  useEffect(() => {
    let current = true;
    title.current?.focus();
    api(path).then(
      (data) => { if (current) show(data); },
      (problem) => { if (current) setError(problem.message); },
    );
    return () => { current = false; };
  }, [path]);

  const changed = account && (roles.length !== account.roles.length || roles.some((role) => !account.roles.includes(role)));
  async function save(event) {
    event.preventDefault();
    if (busy || !changed || !reason.trim()) return;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const confirmed = await confirm({ title: `Alterar acessos de ${account.nick}?`, confirmLabel: "Salvar acessos",
        body: <p>{roleNames(account.roles)} → {roleNames(roles)}</p> });
      if (!confirmed) return;
      show(await api(`${path}/roles`, { roles, previous: account.roles, reason: reason.trim() }));
      setReason("");
      setNotice("Acessos atualizados.");
    } catch (problem) {
      setError(problem.message);
      if (problem.status === 409) {
        try { show(await api(path)); } catch (refreshError) { setError(refreshError.message); }
      }
    } finally { setBusy(false); }
  }

  return <section className="panel moderation-card" aria-labelledby="panel-account-name" aria-busy={busy}>
    <h2 id="panel-account-name" ref={title} tabIndex={-1}>{account?.nick ?? `Conta #${id}`}</h2>
    {error && <p role="alert" className="bad">{error}</p>}
    {notice && <p role="status">{notice}</p>}
    {!account && !error && <p role="status">Carregando conta…</p>}
    {account && <>
      {!account.editable && <p>Conta protegida. Os acessos são somente para consulta.</p>}
      {!!account.external_roles.length && <p>Acessos gerenciados fora deste painel: {roleNames(account.external_roles)}.</p>}
      {account.playtest_source === "central" && <p>Playtest pela Central: {account.playtester ? "ativo" : "inativo"}.</p>}
      <form className="moderation-card" onSubmit={save}>
        <fieldset className="moderation-card" disabled={busy || !account.editable}>
          <legend>Tipos de conta</legend>
          {Object.entries(ROLE_NAMES).filter(([role]) => role !== "moderation_view"
            && (role !== "playtester" || account.playtest_source === "local")).map(([role, label]) => <label key={role}>
            <input type="checkbox" checked={roles.includes(role)} onChange={(event) => {
              setRoles(event.target.checked ? [...roles, role] : roles.filter((value) => value !== role));
            }} /> {label}
          </label>)}
          {roles.length === 0 && <p>Acesso local de jogador.</p>}
        </fieldset>
        {account.editable && <>
          <label htmlFor="panel-account-reason">Motivo da mudança</label>
          <textarea id="panel-account-reason" required rows={3} maxLength={200} value={reason} disabled={busy}
            onChange={(event) => setReason(event.target.value)} />
          <button type="submit" disabled={busy || !changed || !reason.trim()}>Revisar mudança</button>
        </>}
      </form>
      <h3>Histórico</h3>
      {account.history.length ? <ul className="moderation-list">
        {account.history.map((entry) => <li key={entry.id}>
          <strong>{roleNames(entry.before)} → {roleNames(entry.after)}</strong>
          <p>{entry.reason}</p>
          <small>{entry.actor_id ? `Usuário #${entry.actor_id} · ` : ""}
            <time dateTime={entry.created}>{date.format(new Date(entry.created))}</time></small>
        </li>)}
      </ul> : <p className="muted">Nenhuma mudança registrada.</p>}
    </>}
  </section>;
}
