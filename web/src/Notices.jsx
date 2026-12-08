import { useEffect, useState } from "react";
import { api } from "./api.js";
import { fmtDate } from "./PatchNotes.jsx";
import { FounderBanner } from "./Founder.jsx";
import { pendingText } from "./community.js";
import "./notices.css";
import "./community.css";

// Avisos do dono (SPEC-DOTA86-039). O texto é sempre texto (o React escapa): nunca vira HTML.
const KIND = { novidade: "Novidade", manutencao: "Manutenção", evento: "Evento", aviso: "Aviso" };
const when = (n) => fmtDate(n.starts.slice(0, 10));

export function NoticeBody({ n, fixed = false }) {
  return (
    <div className="notice-body">
      <p className="notice-head">
        {fixed && <span className="notice-kind evento">Fixado</span>}
        <span className={`notice-kind ${n.kind}`}>{KIND[n.kind] ?? KIND.aviso}</span> <b>{n.title}</b>
        <span className="small muted"> · {when(n)}{n.ended ? " · encerrado" : ""}</span>
      </p>
      <p className="notice-text">{n.text}</p>
      {n.link && !n.ended && (
        <a className="notice-link" href={n.link} data-keeps-panel
          {...(n.link.startsWith("#") ? {} : { target: "_blank", rel: "noopener noreferrer" })}>
          {/discord/i.test(n.link) && <span className="notice-discord" aria-hidden="true" />}
          {n.link_label}
        </a>
      )}
    </div>
  );
}

// Início: o quadro de Avisos fica em Novidades, recolhido no fim (PLAN-DOTA86-074 §2.3). O Pacote Fundador (se a conta o vê) fica fixado no
// topo; depois, os avisos fixados (sem "Entendi") e até 3 não lidos (o servidor escolhe). SPEC-DOTA86-050.
export default function HomeNotices({ ctx, onUnread }) {
  const [st, setSt] = useState(null);
  const [busy, setBusy] = useState(null);
  useEffect(() => { api("notices").then(setSt).catch(() => {}); }, []);
  const unread = st?.home.filter((n) => !n.pinned).length;
  useEffect(() => { if (unread != null) onUnread?.(unread); }, [unread]); // eslint-disable-line react-hooks/exhaustive-deps
  const read = async (id) => {
    setBusy(id);
    try { setSt(await api("notices", { read: id })); } catch { /* tenta de novo no próximo clique */ }
    setBusy(null);
  };
  return (
    <section className="panel notices" aria-labelledby="notices-title">
      <h2 id="notices-title">
        <img src="/marizverso/symbol-1x.png" width="28" height="28" alt=""
          srcSet="/marizverso/symbol-1x.png 1x, /marizverso/symbol-2x.png 2x, /marizverso/symbol-4x.png 4x" />
        Avisos
      </h2>
      <FounderBanner ctx={ctx} pinned />
      {st?.home.map((n) => (
        <article key={n.id} className={n.pinned ? "notice" : "notice with-action"}>
          <NoticeBody n={n} fixed={n.pinned} />
          {!n.pinned && (
            <button type="button" className="small" disabled={busy === n.id} onClick={() => read(n.id)}
              aria-label={`Entendi: ${n.title}`}>Entendi</button>
          )}
        </article>
      ))}
      {st && !st.home.length && !ctx.me.founder?.offer && <p className="small muted notices-empty">Nenhum aviso novo.</p>}
      {ctx.me.community?.pending > 0 && (
        <a className="notices-vote" href="#/comunidade?aba=equipe">{pendingText(ctx.me.community.pending)}</a>
      )}
      <div className="notices-foot">
        <a className="small notices-all" href={ctx.me.community ? "#/comunidade" : "#/avisos"}>
          {ctx.me.community ? "Ver a Comunidade" : "Ver todos os avisos"}</a>
        <p className="small muted notices-sign">Atenciosamente, equipe Marizverso.</p>
      </div>
    </section>
  );
}

// #/avisos: tudo o que já começou, do mais novo para o mais antigo. Só leitura.
export function NoticesPage({ ctx }) {
  const [list, setList] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => { api("notices").then((st) => setList(st.history)).catch((e) => setError(e.message)); }, []);
  return (
    <div className="grid notices-page">
      <h1 style={{ margin: 0 }}>Avisos</h1>
      <FounderBanner ctx={ctx} pinned />
      {error && <div className="error">{error}</div>}
      {!list && !error && <p className="muted">Carregando…</p>}
      {list?.length === 0 && !ctx.me.founder?.offer && <p className="muted">Ainda não há aviso.</p>}
      {list?.map((n) => <article key={n.id} className="panel notice"><NoticeBody n={n} /></article>)}
      <a className="small notices-all" href="#/log">Ver o Log de patches</a>
    </div>
  );
}
