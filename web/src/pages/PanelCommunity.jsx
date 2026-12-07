import { useEffect, useState } from "react";
import { KIND_LABEL, api, apiUpload } from "../api.js";
import PollCard from "../PollCard.jsx";
import "./moderation.css";

// Painel da Comunidade (PLAN-DOTA86-068): votações e avisos. Cada ação devolve o painel atualizado.
const STATE = { draft: "Rascunho", open: "Aberta", closed: "Encerrada", cancelled: "Cancelada" };
const MAX_UPLOAD = 900 * 1024;

export default function PanelCommunity({ ctx }) {
  return (
    <section aria-labelledby="panel-community-title" className="grid community">
      <h1 id="panel-community-title" style={{ margin: 0 }}>Comunidade · painel</h1>
      {ctx.me.community?.manage ? <Panel ctx={ctx} /> : <p role="alert">Você não tem acesso ao painel da Comunidade.</p>}
    </section>
  );
}

function Panel({ ctx }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [editing, setEditing] = useState(null);       // null, "new" ou o id do rascunho

  useEffect(() => { api("panel/community").then(setData).catch((e) => setError(e.message)); }, []);

  // devolve a resposta, ou null se falhou (o erro fica na tela)
  const run = async (request, done) => {
    setBusy(true);
    setError("");
    let out = null;
    try {
      out = await request();
      setData(out);
      if (done) ctx.notify(done);
      await ctx.refresh();
    } catch (e) { setError(e.message); }
    setBusy(false);
    return out;
  };

  if (!data) return error ? <p role="alert" className="bad">{error}</p> : <p role="status">Carregando…</p>;
  const draft = typeof editing === "number" ? data.polls.find((p) => p.id === editing && p.state === "draft") : null;
  return (
    <>
      {error && <p role="alert" className="error">{error}</p>}
      <h2>Votações</h2>
      {editing === "new" || draft ? (
        <PollForm key={draft?.id ?? "new"} ctx={ctx} limits={data.limits} poll={draft} busy={busy} run={run}
          onSaved={setEditing} onClose={() => setEditing(null)} />
      ) : (
        <button type="button" className="primary community-new" onClick={() => setEditing("new")}>Nova votação</button>
      )}
      {data.polls.length === 0 && <p className="muted">Nenhuma votação ainda.</p>}
      {data.polls.map((p) => <Row key={p.id} ctx={ctx} poll={p} busy={busy} run={run} onEdit={() => setEditing(p.id)} />)}

      <h2>Avisos</h2>
      <NoticeForm kinds={data.notice_kinds} busy={busy} run={run} />
      <ul className="moderation-list">
        {data.notices.map((n) => (
          <li key={n.id} className="panel moderation-toolbar">
            <span><b>{n.title}</b> <span className="small muted">
              {n.ended ? "encerrado" : "no ar"}{n.pinned ? " · fixado" : ""}{n.audience === "vip" ? " · só Dotinha+" : ""}
            </span></span>
            {!n.ended && (
              <button type="button" disabled={busy} aria-label={`Encerrar o aviso ${n.title}`} onClick={async () => {
                if (await ctx.confirm({ title: "Encerrar o aviso?", confirmLabel: "Encerrar", body: <p>{n.title}</p> })) {
                  run(() => api(`panel/community/notices/${n.id}/end`, {}), "Aviso encerrado.");
                }
              }}>Encerrar</button>
            )}
          </li>
        ))}
      </ul>
    </>
  );
}

function Row({ ctx, poll, busy, run, onEdit }) {
  const [text, setText] = useState("");
  const act = async (action, done, body = {}, ask = null) => {
    if (ask && !(await ctx.confirm(ask))) return;
    if (await run(() => api(`panel/community/polls/${poll.id}/${action}`, body), done)) setText("");
  };
  return (
    <div className="community-row">
      <p className="small"><span className="tag">{STATE[poll.state]}</span> {poll.kind === "image" ? "Imagem" : "Texto"}</p>
      <PollCard poll={poll} cat={ctx.cat} />
      {poll.state === "draft" && (
        <div className="row">
          <button type="button" disabled={busy} onClick={onEdit}>Editar</button>
          <button type="button" className="primary" disabled={busy} onClick={() => act("publish", "Votação publicada.", {},
            { title: "Publicar a votação?", confirmLabel: "Publicar",
              body: <p>Ela abre agora por {poll.days} dia(s). Depois do primeiro voto não muda mais.</p> })}>Publicar</button>
          <button type="button" disabled={busy} onClick={() => act("delete", "Rascunho apagado.", {},
            { title: "Apagar o rascunho?", confirmLabel: "Apagar", danger: true, body: <p>{poll.title}</p> })}>Apagar</button>
        </div>
      )}
      {poll.state === "open" && (
        <div className="row">
          <button type="button" disabled={busy} onClick={() => act("close", "Votação encerrada.", {},
            { title: "Encerrar agora?", confirmLabel: "Encerrar", body: <p>Ninguém mais vota. Não dá para reabrir.</p> })}>Encerrar agora</button>
          {poll.total === 0 && (
            <button type="button" disabled={busy} onClick={() => act("unpublish", "Voltou para rascunho.")}>Voltar para rascunho</button>
          )}
          <label className="field"><span>Motivo do cancelamento (aparece para todos)</span>
            <input maxLength={200} value={text} onChange={(e) => setText(e.target.value)} /></label>
          <button type="button" disabled={busy || !text.trim()} onClick={() => act("cancel", "Votação cancelada.", { reason: text },
            { title: "Cancelar a votação?", confirmLabel: "Cancelar votação", danger: true, body: <p>O resultado não será mostrado.</p> })}>Cancelar votação</button>
        </div>
      )}
      {poll.state === "closed" && (
        <div className="row">
          <label className="field"><span>Decisão da equipe (aparece para todos)</span>
            <input maxLength={400} value={text} onChange={(e) => setText(e.target.value)} /></label>
          <button type="button" disabled={busy || !text.trim()} onClick={() => act("decide", "Decisão registrada.", { decision: text })}>
            {poll.decision ? "Trocar decisão" : "Registrar decisão"}</button>
        </div>
      )}
    </div>
  );
}

const blank = () => ({ label: "", alt: "" });

function PollForm({ ctx, limits, poll, busy, run, onSaved, onClose }) {
  const [form, setForm] = useState(() => ({
    title: poll?.title ?? "", text: poll?.text ?? "", kind: poll?.kind ?? "text", days: poll?.days ?? limits.days,
    card: poll?.card ?? { kind: "", card_id: "" },
    options: poll ? poll.options.map(({ id, label, alt }) => ({ id, label, alt })) : [blank(), blank()],
  }));
  const [dirty, setDirty] = useState(!poll);
  const [fileError, setFileError] = useState("");
  const set = (patch) => { setForm((f) => ({ ...f, ...patch })); setDirty(true); };
  const setOption = (i, patch) => set({ options: form.options.map((o, n) => (n === i ? { ...o, ...patch } : o)) });
  const image = form.kind === "image";
  const cards = Object.values(ctx.cat[form.card.kind] ?? {}).sort((a, b) => a.name.localeCompare(b.name, "pt-BR"));

  const save = async (e) => {
    e.preventDefault();
    const body = { ...form, days: Number(form.days), card: form.card.card_id ? form.card : null };
    const out = await run(() => api(poll ? `panel/community/polls/${poll.id}` : "panel/community/polls", body), "Rascunho salvo.");
    if (!out) return;
    const saved = out.polls.find((p) => p.id === out.saved);
    if (saved) setForm((f) => ({ ...f, options: saved.options.map(({ id, label, alt }) => ({ id, label, alt })) }));
    setDirty(false);
    onSaved(out.saved);
  };
  const upload = (option, file) => {
    setFileError("");
    if (!file) return;
    if (file.size > MAX_UPLOAD) { setFileError(`"${file.name}" passa de ${MAX_UPLOAD / 1024} KB. Reduza a imagem e envie de novo.`); return; }
    const data = new FormData();
    data.append("file", file);
    run(() => apiUpload(`panel/community/options/${option.id}/image`, data), "Imagem enviada.");
  };

  return (
    <form className="panel moderation-card" onSubmit={save} aria-label={poll ? "Editar rascunho" : "Nova votação"}>
      <label className="field"><span>Título</span>
        <input required maxLength={80} value={form.title} onChange={(e) => set({ title: e.target.value })} /></label>
      <label className="field"><span>Explicação (opcional)</span>
        <textarea rows={3} maxLength={400} value={form.text} onChange={(e) => set({ text: e.target.value })} /></label>
      <div className="row">
        <label className="field"><span>Tipo</span>
          <select value={form.kind} onChange={(e) => set({ kind: e.target.value })}>
            <option value="text">Texto (decisão do jogo)</option>
            <option value="image">Imagem (design de carta)</option>
          </select></label>
        <label className="field"><span>Prazo em dias (1 a {limits.max_days})</span>
          <input type="number" min={1} max={limits.max_days} required value={form.days} onChange={(e) => set({ days: e.target.value })} /></label>
        {image && (
          <>
            <label className="field"><span>Moldura de carta (opcional)</span>
              <select value={form.card.kind} onChange={(e) => set({ card: { kind: e.target.value, card_id: "" } })}>
                <option value="">Sem moldura</option>
                {["hero", "pro", "item", "team"].map((k) => <option key={k} value={k}>{KIND_LABEL[k]}</option>)}
              </select></label>
            {form.card.kind && (
              <label className="field"><span>Carta</span>
                <select required value={form.card.card_id} onChange={(e) => set({ card: { ...form.card, card_id: e.target.value } })}>
                  <option value="">Escolha…</option>
                  {cards.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select></label>
            )}
          </>
        )}
      </div>

      {form.options.map((o, i) => (
        <fieldset key={o.id ?? `n${i}`} className="community-option">
          <legend>Opção {i + 1}</legend>
          <label className="field"><span>Nome</span>
            <input required maxLength={60} value={o.label} onChange={(e) => setOption(i, { label: e.target.value })} /></label>
          {image && (
            <>
              <label className="field"><span>Descrição da imagem (para leitor de tela)</span>
                <input maxLength={120} value={o.alt} onChange={(e) => setOption(i, { alt: e.target.value })} /></label>
              {o.id && !dirty ? (
                <label className="field"><span>Imagem PNG, JPEG ou WebP, até 900 KB</span>
                  <input type="file" accept="image/png,image/jpeg,image/webp" disabled={busy}
                    onChange={(e) => { upload(o, e.target.files[0]); e.target.value = ""; }} /></label>
              ) : <p className="small muted">Salve o rascunho para enviar a imagem.</p>}
              {poll?.options.find((x) => x.id === o.id)?.image && (
                <img className="community-thumb" src={poll.options.find((x) => x.id === o.id).image} alt={o.alt} />
              )}
            </>
          )}
          {form.options.length > limits.min && (
            <button type="button" className="small" onClick={() => set({ options: form.options.filter((_, n) => n !== i) })}>
              Remover opção {i + 1}</button>
          )}
        </fieldset>
      ))}
      {fileError && <p role="alert" className="bad">{fileError}</p>}
      <div className="row">
        {form.options.length < limits.max && (
          <button type="button" onClick={() => set({ options: [...form.options, blank()] })}>Adicionar opção</button>
        )}
        <button type="submit" className="primary" disabled={busy || !dirty}>Salvar rascunho</button>
        <button type="button" onClick={onClose}>Fechar</button>
      </div>
      <p className="small muted">Publique pela lista abaixo, depois de salvar. Use só arte própria ou autorizada.</p>
    </form>
  );
}

const EMPTY_NOTICE = { title: "", text: "", kind: "aviso", days: "", pinned: false, vip: false, link: "", link_label: "" };

function NoticeForm({ kinds, busy, run }) {
  const [form, setForm] = useState(EMPTY_NOTICE);
  const set = (patch) => setForm((f) => ({ ...f, ...patch }));
  const send = async (e) => {
    e.preventDefault();
    const body = { ...form, days: form.days === "" ? null : Number(form.days) };
    if (await run(() => api("panel/community/notices", body), "Aviso publicado.")) setForm(EMPTY_NOTICE);
  };
  return (
    <form className="panel moderation-card" onSubmit={send} aria-label="Novo aviso">
      <label className="field"><span>Título</span>
        <input required maxLength={80} value={form.title} onChange={(e) => set({ title: e.target.value })} /></label>
      <label className="field"><span>Texto</span>
        <textarea required rows={3} maxLength={400} value={form.text} onChange={(e) => set({ text: e.target.value })} /></label>
      <div className="row">
        <label className="field"><span>Tipo</span>
          <select value={form.kind} onChange={(e) => set({ kind: e.target.value })}>
            {kinds.map(([id, label]) => <option key={id} value={id}>{label}</option>)}
          </select></label>
        <label className="field"><span>Dias no ar (vazio = até encerrar)</span>
          <input type="number" min={1} max={30} value={form.days} onChange={(e) => set({ days: e.target.value })} /></label>
        <label className="community-check"><input type="checkbox" checked={form.pinned} onChange={(e) => set({ pinned: e.target.checked })} /> Fixar</label>
        <label className="community-check"><input type="checkbox" checked={form.vip} onChange={(e) => set({ vip: e.target.checked })} /> Só Dotinha+</label>
      </div>
      <div className="row">
        <label className="field"><span>Link (#/… ou https://marizverso.com/…)</span>
          <input maxLength={200} value={form.link} onChange={(e) => set({ link: e.target.value })} /></label>
        <label className="field"><span>Rótulo do link</span>
          <input maxLength={30} value={form.link_label} onChange={(e) => set({ link_label: e.target.value })} /></label>
      </div>
      <button type="submit" className="primary community-new" disabled={busy}>Publicar aviso</button>
    </form>
  );
}
