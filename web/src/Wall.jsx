import { useEffect, useRef, useState } from "react";
import { api, apiUpload } from "./api.js";
import { POST_KIND, POST_STATUS, POST_VIEWS, REPORT_CATEGORIES, appendPosts, emptyWallText, likesText, when } from "./community.js";
import { ACCEPT, shrinkImage } from "./postImage.js";
import PostPicture from "./PostPicture.jsx";
import { newRequestId } from "./sponsorship.js";
import "./community.css";

// Mural da comunidade (PLAN-DOTA86-071). Título, texto e resposta são sempre texto (o React escapa).
export default function Wall({ ctx }) {
  const [view, setView] = useState("hot");
  const [kind, setKind] = useState("");
  const [data, setData] = useState(null);       // última resposta, com `posts` acumulados
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [writing, setWriting] = useState(false);
  const asked = useRef(0);                      // só a resposta do último pedido vale

  const load = async (page = 1) => {
    const mine = ++asked.current;
    setLoading(true);
    setError("");
    try {
      const out = await api(`posts?view=${view}&kind=${kind}&page=${page}`);
      if (mine !== asked.current) return;
      setData((old) => (page === 1 ? out : { ...out, posts: appendPosts(old.posts, out.posts) }));
    } catch (e) {
      if (mine !== asked.current) return;
      setError(e.message);
    }
    setLoading(false);
  };
  // troca a lista sem perder o resto (limites e permissões): o formulário aberto depende deles
  useEffect(() => { setData((d) => d && { ...d, posts: null, more: false }); load(); }, [view, kind]); // eslint-disable-line react-hooks/exhaustive-deps

  const patch = (id, changes) => setData((d) => ({ ...d, posts: d.posts.map((p) => (p.id === id ? { ...p, ...changes } : p)) }));
  const sent = () => {
    setWriting(false);
    ctx.notify("Post enviado. Ele aparece para todos depois da análise.");
    if (view === "mine" && !kind) load();
    else { setKind(""); setView("mine"); }
    ctx.refresh();
  };

  return (
    <div className="grid wall">
      <p className="muted small wall-lead">
        Dicas e ideias dos jogadores. As curtidas orientam a equipe, que pode responder; nada muda no jogo sozinho.
      </p>
      {writing
        ? <PostForm ctx={ctx} limits={data.limits} onSent={sent} onClose={() => setWriting(false)} />
        : data?.can_post && <button type="button" className="primary community-new" onClick={() => setWriting(true)}>Publicar no Mural</button>}
      {data && !data.can_post && <p className="muted small">{data.why_not}</p>}

      <div className="row wall-filters">
        <div className="row" role="group" aria-label="Ordem do Mural">
          {POST_VIEWS.map(([id, label]) => (
            <button key={id} type="button" className={`chip ${view === id ? "on" : ""}`} aria-pressed={view === id}
              onClick={() => setView(id)}>{label}</button>
          ))}
        </div>
        <select aria-label="Tipo de post" value={kind} onChange={(e) => setKind(e.target.value)}>
          <option value="">Dicas e ideias</option>
          <option value="tip">Só dicas</option>
          <option value="idea">Só ideias</option>
        </select>
      </div>

      {error && <div className="error" role="alert">{error} <button type="button" className="small" onClick={() => load()}>Tentar de novo</button></div>}
      {!data?.posts && !error && <p className="muted" role="status">Carregando…</p>}
      {data?.posts?.length === 0 && <p className="muted">{emptyWallText(view)}</p>}
      {data?.posts?.map((p) => (
        <PostCard key={p.id} ctx={ctx} post={p} canLike={data.can_like} patch={patch} reload={() => load()} />
      ))}
      {data?.more && (
        <button type="button" className="community-new" disabled={loading} onClick={() => load(data.page + 1)}>Carregar mais</button>
      )}
    </div>
  );
}

function PostCard({ ctx, post, canLike, patch, reload }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [reporting, setReporting] = useState(false);
  const [category, setCategory] = useState("");
  const gone = post.own && ["rejected", "removed"].includes(post.status);
  const live = !post.own || post.status === "published";

  const run = async (request) => {
    setBusy(true);
    setError("");
    try { await request(); } catch (e) { setError(e.message); }
    setBusy(false);
  };
  const like = () => run(async () => {
    const out = await api(`posts/${post.id}/like`, { liked: !post.liked });
    patch(post.id, { liked: out.liked, likes: out.likes });
  });
  const report = (e) => {
    e.preventDefault();
    run(async () => {
      await api(`posts/${post.id}/report`, { category });
      setReporting(false);
      ctx.notify("Denúncia enviada para a moderação.");
    });
  };
  const remove = async () => {
    const ok = await ctx.confirm({ title: "Apagar o seu post?", confirmLabel: "Apagar", danger: true,
      body: <p>O texto e as curtidas somem e não dá para recuperar. O envio continua contando no limite do dia.</p> });
    if (ok) run(async () => { await api(`posts/${post.id}/delete`, {}); ctx.notify("Post apagado."); reload(); });
  };

  const title = gone ? `Post ${POST_STATUS[post.status].toLowerCase()}` : post.title;
  return (
    <article className="panel post" aria-label={title}>
      <header>
        <p className="row post-head">
          <span className="tag">{POST_KIND[post.kind]}</span>
          {post.own && <span className={`tag ${post.status === "published" ? "ok" : "warn"}`}>{POST_STATUS[post.status]}</span>}
        </p>
        <h3>{title}</h3>
        <p className="small muted">{post.own ? "Você" : post.author} · {when(post.date)}</p>
      </header>
      {post.text && <p className="post-text">{post.text}</p>}
      {post.image && <PostPicture image={post.image} title={post.title} />}
      {post.own && post.reason && <p className="small">Motivo da equipe: {post.reason}</p>}
      {post.reply && (
        <div className="post-reply">
          <p><b>Equipe Marizverso</b> <span className="tag">{post.reply.label}</span></p>
          {post.reply.text && <p className="post-text">{post.reply.text}</p>}
        </div>
      )}
      {!gone && (
        <div className="row">
          {live && (post.own || !canLike
            ? <span className="small muted">{likesText(post.likes)}</span>
            : <button type="button" className={`chip ${post.liked ? "on" : ""}`} aria-pressed={post.liked} disabled={busy}
                aria-label={`Curtir "${post.title}": ${likesText(post.likes)}`} onClick={like}>
                {post.liked ? "Curtido" : "Curtir"} · {post.likes}</button>)}
          <span className="spacer" />
          {post.own
            ? <button type="button" className="ghost small" disabled={busy} onClick={remove}>Apagar</button>
            : canLike && <button type="button" className="ghost small" aria-expanded={reporting} onClick={() => setReporting(!reporting)}>Denunciar</button>}
        </div>
      )}
      {gone && <div className="row"><button type="button" className="ghost small" disabled={busy} onClick={remove}>Apagar da minha lista</button></div>}
      {reporting && (
        <form className="row" onSubmit={report}>
          <select required aria-label="Motivo da denúncia" value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="">Escolha o motivo…</option>
            {REPORT_CATEGORIES.filter(([id]) => id !== "image" || post.image).map(([id, label]) => <option key={id} value={id}>{label}</option>)}
          </select>
          <button type="submit" disabled={busy || !category}>Enviar denúncia</button>
          <button type="button" className="ghost" onClick={() => setReporting(false)}>Cancelar</button>
        </form>
      )}
      {error && <p className="bad small" role="alert">{error}</p>}
    </article>
  );
}

const EMPTY = { kind: "tip", title: "", text: "", rules: false };

function PostForm({ ctx, limits, onSent, onClose }) {
  const [form, setForm] = useState(EMPTY);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const retry = useRef({});                    // o mesmo conteúdo reenviado usa o mesmo identificador
  const first = useRef(null);
  const [picture, setPicture] = useState(null);     // { file, url } já reduzida
  const [alt, setAlt] = useState("");
  const [preparing, setPreparing] = useState(false);
  const set = (changes) => setForm((f) => ({ ...f, ...changes }));
  const written = Boolean(form.title || form.text || picture);

  useEffect(() => () => { if (picture) URL.revokeObjectURL(picture.url); }, [picture]);
  const choose = async (input) => {
    const file = input.files[0];
    if (!file) return;
    setError("");
    setPreparing(true);
    try {
      const small = await shrinkImage(file, limits);
      setPicture({ file: small, url: URL.createObjectURL(small), id: newRequestId() });
    } catch (e) {
      input.value = "";
      setPicture(null);
      setError(e.message);
    }
    setPreparing(false);
  };

  useEffect(() => { first.current?.focus(); }, []);
  useEffect(() => {
    ctx.setLeaveGuard(written ? () => true : null);
    return () => ctx.setLeaveGuard(null);
  }, [written]); // eslint-disable-line react-hooks/exhaustive-deps

  const send = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    const key = JSON.stringify([form, picture?.id, alt]);
    if (retry.current.key !== key) retry.current = { key, nonce: newRequestId() };
    try {
      if (picture) {
        const data = new FormData();
        Object.entries({ ...form, alt, nonce: retry.current.nonce }).forEach(([k, v]) => data.append(k, String(v)));
        data.append("file", picture.file);
        await apiUpload("posts/create", data);
      } else {
        await api("posts/create", { ...form, nonce: retry.current.nonce });
      }
      ctx.setLeaveGuard(null);
      onSent();
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  };
  const close = async () => {
    if (written && !(await ctx.confirm({ title: "Descartar o post?", confirmLabel: "Descartar", danger: true,
      body: <p>O que você escreveu vai se perder.</p> }))) return;
    onClose();
  };

  return (
    <form className="panel wall-form" onSubmit={send} aria-label="Novo post">
      <label className="field"><span>Tipo</span>
        <select ref={first} value={form.kind} onChange={(e) => set({ kind: e.target.value })}>
          {Object.entries(POST_KIND).map(([id, label]) => <option key={id} value={id}>{label}</option>)}
        </select></label>
      <label className="field"><span>Título ({form.title.length}/{limits.title})</span>
        <input required maxLength={limits.title} value={form.title} onChange={(e) => set({ title: e.target.value })} /></label>
      <label className="field"><span>Texto ({form.text.length}/{limits.text})</span>
        <textarea required rows={5} maxLength={limits.text} value={form.text} onChange={(e) => set({ text: e.target.value })} /></label>
      <label className="field"><span>Imagem (opcional): PNG, JPEG ou WebP</span>
        <input type="file" accept={ACCEPT.join(",")} disabled={busy || preparing} onChange={(e) => choose(e.target)} /></label>
      {preparing && <p className="small muted" role="status">Preparando a imagem…</p>}
      {picture && (
        <>
          <img className="post-preview" src={picture.url} alt="Prévia da imagem escolhida" />
          <button type="button" className="community-new" onClick={(e) => {
            e.currentTarget.form.querySelector("input[type=file]").value = "";
            setPicture(null);
            setAlt("");
          }}>Tirar a imagem</button>
          <label className="field"><span>Descrição da imagem (para quem usa leitor de tela)</span>
            <input required maxLength={limits.alt} value={alt} onChange={(e) => setAlt(e.target.value)} /></label>
        </>
      )}
      <div className="small">
        <p><b>Regras do Mural</b></p>
        <ul>
          <li>Sem ofensa, assédio ou spam.</li>
          <li>Sem dados pessoais seus ou de outras pessoas, inclusive nicks e conversas em capturas de tela.</li>
          <li>Sem imagem imprópria.</li>
          <li>Só conteúdo seu ou que você tem direito de usar. Sem links.</li>
          <li>A equipe aprova antes de aparecer e pode recusar ou remover.</li>
        </ul>
      </div>
      <label className="community-check">
        <input type="checkbox" required checked={form.rules} onChange={(e) => set({ rules: e.target.checked })} /> Aceito as regras do Mural
      </label>
      <p className="small muted">Até {limits.per_day} envios por dia e {limits.pending} aguardando análise.</p>
      {error && <p className="error" role="alert">{error}</p>}
      <div className="row">
        <button type="submit" className="primary" disabled={busy || preparing}>Enviar para análise</button>
        <button type="button" onClick={close}>Fechar</button>
      </div>
    </form>
  );
}
