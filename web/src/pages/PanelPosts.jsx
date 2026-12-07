import { useEffect, useState } from "react";
import { api } from "../api.js";
import { POST_KIND, POST_STATUS, when } from "../community.js";
import PostPicture from "../PostPicture.jsx";
import "../community.css";
import "./moderation.css";

// Moderação do Mural (PLAN-DOTA86-071). Cada ação devolve a fila atualizada.
export default function PanelPosts({ ctx }) {
  return (
    <section aria-labelledby="panel-posts-title" className="grid community">
      <h1 id="panel-posts-title" style={{ margin: 0 }}>Mural · moderação</h1>
      {ctx.me.community?.posts?.moderate ? <Panel ctx={ctx} /> : <p role="alert">Você não tem acesso à moderação do Mural.</p>}
    </section>
  );
}

function Panel({ ctx }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const load = () => api("panel/posts").then((d) => { setData(d); setError(""); }).catch((e) => setError(e.message));
  useEffect(() => { load(); }, []);

  // devolve true se deu certo; em erro a fila é relida (outra pessoa pode ter decidido antes)
  const run = async (path, body, done) => {
    setBusy(true);
    setError("");
    let ok = false;
    try {
      setData(await api(`panel/posts/${path}`, body));
      ok = true;
      ctx.notify(done);
      await ctx.refresh();
    } catch (e) {
      setError(e.message);
      api("panel/posts").then(setData).catch(() => {});
    }
    setBusy(false);
    return ok;
  };

  if (!data) {
    return error
      ? <p role="alert" className="bad">{error} <button type="button" onClick={load}>Tentar de novo</button></p>
      : <p role="status">Carregando…</p>;
  }
  const queued = new Set(data.queue.map((p) => p.id));
  const published = data.published.filter((p) => !queued.has(p.id));
  const row = (p) => <Row key={p.id} ctx={ctx} post={p} busy={busy} run={run} canAnswer={data.can_answer} replies={data.replies} />;
  return (
    <>
      {error && <p role="alert" className="error">{error}</p>}
      <h2>Fila ({data.waiting})</h2>
      {data.queue.length === 0 && <p className="muted">Nada esperando análise.</p>}
      {data.queue.map(row)}
      <h2>No ar</h2>
      {published.length === 0 && <p className="muted">Nenhum post publicado.</p>}
      {published.map(row)}
    </>
  );
}

function Row({ ctx, post, busy, run, canAnswer, replies }) {
  const [reason, setReason] = useState("");
  const [status, setStatus] = useState(post.reply_status);
  const [reply, setReply] = useState(post.reply);
  const reports = Object.entries(post.reports);
  const pending = post.status === "pending";
  const why = { reason: reason.trim() };

  const act = async (action, done, body = {}, ask = null) => {
    if (ask && !(await ctx.confirm(ask))) return;
    if (await run(`${post.id}/${action}`, body, done)) setReason("");
  };
  const author = async (action, done) => {
    if (await run(`authors/${post.author_id}/${action}`, why, done)) setReason("");
  };

  return (
    <article className="panel post" aria-label={post.title}>
      <header>
        <p className="row post-head">
          <span className="tag">{POST_KIND[post.kind]}</span>
          <span className={`tag ${post.status === "published" ? "ok" : "warn"}`}>{POST_STATUS[post.status]}</span>
          {post.suspended && <span className="tag bad">Autor suspenso</span>}
        </p>
        <h3>{post.title}</h3>
        <p className="small muted">{post.author} · {when(post.date)}</p>
      </header>
      <p className="post-text">{post.text}</p>
      {post.image && (
        <>
          <PostPicture image={post.image} title={post.title} />
          <p className="small muted">Descrição: {post.image.alt}</p>
        </>
      )}
      {reports.length > 0 && (
        <p className="small bad">Denúncias: {reports.map(([label, n]) => `${label} (${n})`).join(", ")}</p>
      )}

      <label className="field"><span>Motivo (para recusar, remover ou suspender; o autor vê o da recusa e da remoção)</span>
        <input maxLength={200} value={reason} onChange={(e) => setReason(e.target.value)} /></label>
      <div className="row">
        {(pending || post.status === "held" || reports.length > 0) && (
          <button type="button" className="primary" disabled={busy} onClick={() => act("approve", pending ? "Post publicado." : "Post mantido no ar.")}>
            {pending ? "Aprovar" : post.status === "held" ? "Devolver ao Mural" : "Manter no ar"}</button>
        )}
        <button type="button" className="danger" disabled={busy || !why.reason}
          onClick={() => act(pending ? "reject" : "remove", pending ? "Post recusado." : "Post removido.", why,
            { title: pending ? "Recusar o post?" : "Remover o post?", confirmLabel: pending ? "Recusar" : "Remover", danger: true,
              body: <p>O título, o texto e a imagem são apagados e não voltam.</p> })}>{pending ? "Recusar" : "Remover"}</button>
        <button type="button" disabled={busy || !why.reason}
          onClick={() => author(post.suspended ? "resume" : "suspend", post.suspended ? "Autor liberado." : "Autor suspenso do Mural.")}>
          {post.suspended ? "Liberar autor" : "Suspender autor"}</button>
      </div>

      {canAnswer && post.status === "published" && (
        <div className="post-reply">
          <label className="field"><span>Situação (aparece para todos)</span>
            <select value={status} onChange={(e) => { setStatus(e.target.value); if (!e.target.value) setReply(""); }}>
              <option value="">Sem resposta</option>
              {replies.map(([id, label]) => <option key={id} value={id}>{label}</option>)}
            </select></label>
          <label className="field"><span>Resposta da equipe (opcional)</span>
            <input maxLength={400} disabled={!status} value={reply} onChange={(e) => setReply(e.target.value)} /></label>
          <button type="button" className="community-new" disabled={busy || (status === post.reply_status && reply === post.reply)}
            onClick={() => act("reply", "Resposta salva.", { status, text: reply })}>Salvar resposta</button>
        </div>
      )}
    </article>
  );
}
