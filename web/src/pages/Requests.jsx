import { useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { EmptyState, Skeleton, Tabs } from "../ui.jsx";
import HelpLink from "../guide/HelpLink.jsx";

// Pedir personagem (PLAN-DOTA86-019 B-007, SPEC-DOTA86-017): o jogador pede a carta que falta no catálogo, os outros dão +1
// e só o dono decide (no admin). O aprovado entra na próxima temporada de catálogo, não na hora. Sem foto, sem moeda.
const KINDS = [["pro", "Pro-player"], ["hero", "Herói"], ["item", "Item"], ["team", "Time"]];
const KIND_LABEL = Object.fromEntries(KINDS);
const STATUS = {
  pending: ["Pendente", ""], reviewing: ["Em análise", "warn"], approved: ["Aprovado", "ok"],
  rejected: ["Recusado", "bad"], exists: ["Já existe", "bad"], added: ["Adicionado ao catálogo", "ok"],
};
const LIVE = new Set(["pending", "reviewing", "approved"]);

function StatusTag({ status }) {
  const [label, cls] = STATUS[status] ?? [status, ""];
  return <span className={`tag ${cls}`}>{label}</span>;
}

export default function Requests({ ctx }) {
  const { me, notify, refresh } = ctx;
  const info = me.requests ?? { enabled: false, left_today: 0, open: 0, unseen: 0 };
  const [tab, setTab] = useState("top");
  const [top, setTop] = useState(null);
  const [mine, setMine] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [form, setForm] = useState({ kind: "pro", name: "", ref: "", note: "" });
  const [found, setFound] = useState({ catalog: [], requests: [] });
  const timer = useRef(null);

  const load = async () => {
    const [t, m] = await Promise.all([api("requests?view=top"), api("requests?view=mine")]);   // abrir "meus" marca os avisos como vistos
    setTop(t);
    setMine(m);
    if (info.unseen) refresh();
  };
  useEffect(() => { load().catch((e) => setError(e.message)); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  // busca primeiro: mostra "já existe" e pedidos parecidos antes de enviar
  useEffect(() => {
    clearTimeout(timer.current);
    if (form.name.trim().length < 2) { setFound({ catalog: [], requests: [] }); return undefined; }
    timer.current = setTimeout(() => {
      api(`requests/search?kind=${form.kind}&q=${encodeURIComponent(form.name.trim())}`).then(setFound, () => {});
    }, 300);
    return () => clearTimeout(timer.current);
  }, [form.kind, form.name]);

  const set = (patch) => setForm((f) => ({ ...f, ...patch }));
  const done = async (msg) => { notify(msg); await Promise.all([load(), refresh()]); };

  const send = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const r = await api("requests/create", form);
      setForm({ kind: form.kind, name: "", ref: "", note: "" });
      await done(r.created ? "Pedido enviado" : "Esse pedido já existia: seu apoio foi registrado");
      setTab(r.created ? "mine" : "top");
    } catch (err) { setError(err.message); }
    setBusy(false);
  };
  const plusOne = async (id) => {
    setBusy(true);
    setError("");
    try { await api(`requests/${id}/vote`, {}); await done("Apoio registrado"); } catch (err) { setError(err.message); }
    setBusy(false);
  };

  const exact = found.catalog.find((c) => c.name.toLowerCase() === form.name.trim().toLowerCase());
  const canSend = info.enabled && !busy && form.name.trim().length >= 2 && !exact && info.left_today > 0;

  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div className="row page-head"><h1 style={{ margin: 0 }}>Pedir personagem</h1><HelpLink ctx={ctx} place="pedidos" /></div>
        <span className="small muted">
          {info.enabled ? <>Pedidos novos hoje: <b>{info.left_today}</b> · abertos: <b>{info.open}</b></> : null}
        </span>
      </div>
      <p className="muted" style={{ margin: 0 }}>
        Falta um pro, herói, item ou time no catálogo? Peça aqui. Outros jogadores dão +1 e só o dono decide: o aprovado entra
        na <b>próxima temporada</b> do catálogo, não na hora. Pedir não custa nada e não paga nada.
      </p>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      {!info.enabled && (
        <div className="panel row" style={{ justifyContent: "space-between" }}>
          <span>Abra o pacote inicial para poder pedir personagens.</span>
          <button type="button" className="primary" onClick={() => ctx.go("loja")}>Ir para a Loja</button>
        </div>
      )}

      <form className="panel grid" onSubmit={send} aria-label="Novo pedido" data-guide="pedidos.form">
        <h3 style={{ margin: 0 }}>Novo pedido</h3>
        <div className="row" style={{ gap: 8, flexWrap: "wrap" }}>
          <select value={form.kind} onChange={(e) => set({ kind: e.target.value })} aria-label="Tipo de carta" disabled={!info.enabled}>
            {KINDS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
          </select>
          <input type="text" value={form.name} maxLength={60} placeholder="nome da carta (ex.: Anti-Mage, N0tail, Blink Dagger)" aria-label="Nome da carta"
            onChange={(e) => set({ name: e.target.value })} disabled={!info.enabled} style={{ flex: 1, minWidth: 180 }} />
        </div>
        {exact && (
          <p className="small bad" role="status" style={{ margin: 0 }}>Já existe no catálogo: <b>{exact.name}</b>. Procure na Coleção ou na Loja.</p>
        )}
        {found.catalog.length > 0 && !exact && (
          <p className="small muted" style={{ margin: 0 }}>Parecido no catálogo: {found.catalog.map((c) => c.name).join(", ")}.</p>
        )}
        {found.requests.length > 0 && (
          <ul className="combos" aria-label="Pedidos parecidos">
            {found.requests.map((r) => (
              <li key={r.id}>
                <b>{r.name}</b> <span className="muted small">{KIND_LABEL[r.kind]} · +{r.votes}</span> <StatusTag status={r.status} />
                {!r.voted && LIVE.has(r.status) && info.enabled && (
                  <button type="button" className="ghost small" disabled={busy} onClick={() => plusOne(r.id)}>Apoiar (+1)</button>
                )}
              </li>
            ))}
          </ul>
        )}
        <input type="text" value={form.ref} maxLength={200} aria-label="Link de referência (opcional)" disabled={!info.enabled}
          placeholder="link da Liquipedia (dota2), do OpenDota (jogador) ou opendota:número (opcional)" onChange={(e) => set({ ref: e.target.value })} />
        <textarea value={form.note} maxLength={200} rows={2} aria-label="Nota (opcional)" disabled={!info.enabled}
          placeholder="por que esta carta? (opcional, sem links; ex.: foi campeão do TI e ainda não está no catálogo)" onChange={(e) => set({ note: e.target.value })} />
        <div className="row">
          <button type="submit" className="primary" disabled={!canSend}>Pedir</button>
          {info.enabled && info.left_today <= 0 && <span className="small muted">Você já fez os pedidos de hoje.</span>}
        </div>
      </form>

      <Tabs label="Pedidos" value={tab} onChange={setTab}
        tabs={[{ id: "top", label: "Mais pedidos", count: top?.length ?? "…" }, { id: "mine", label: "Meus pedidos", count: mine?.length ?? "…" }]} />

      {tab === "top" && (top === null ? <Skeleton lines={5} /> : top.length === 0
        ? <EmptyState icon="crystal" text="Ainda não há pedidos abertos. Seja o primeiro." />
        : (
          <section className="panel grid" aria-label="Mais pedidos">
            {top.map((r) => (
              <div className="row" key={r.id} style={{ justifyContent: "space-between", gap: 8 }}>
                <span><b>{r.name}</b> <span className="muted small">{KIND_LABEL[r.kind]}</span> <StatusTag status={r.status} />
                  {r.season ? <span className="small muted"> · {r.season}</span> : null}</span>
                <span className="row" style={{ gap: 8 }}>
                  <b>+{r.votes}</b>
                  {r.mine ? <span className="small muted">seu pedido</span>
                    : r.voted ? <span className="small muted">você apoiou</span>
                      : <button type="button" className="ghost small" disabled={busy || !info.enabled} onClick={() => plusOne(r.id)}>+1</button>}
                </span>
              </div>
            ))}
          </section>
        ))}

      {tab === "mine" && (mine === null ? <Skeleton lines={4} /> : mine.length === 0
        ? <EmptyState icon="crystal" text="Você ainda não fez pedidos." />
        : (
          <section className="panel grid" aria-label="Meus pedidos">
            {mine.map((r) => (
              <article key={r.id} className="grid" style={{ gap: 4 }}>
                <div className="row" style={{ justifyContent: "space-between" }}>
                  <span><b>{r.name}</b> <span className="muted small">{KIND_LABEL[r.kind]}</span> <StatusTag status={r.status} /></span>
                  <b>+{r.votes}</b>
                </div>
                {r.season && <p className="small" style={{ margin: 0 }}>Entra em: <b>{r.season}</b></p>}
                {r.reason && <p className="small" style={{ margin: 0 }}>Resposta do dono: {r.reason}</p>}
                {r.ref && <p className="small muted" style={{ margin: 0 }}>Referência: {r.ref}</p>}
              </article>
            ))}
          </section>
        ))}
    </div>
  );
}
