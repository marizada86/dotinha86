import { useEffect, useState } from "react";
import { api } from "./api.js";
import { Glyph } from "./Icons.jsx";
import { fmtDate } from "./PatchNotes.jsx";
import { FounderBanner } from "./Founder.jsx";
import "./notices.css";

// Avisos do dono (SPEC-DOTA86-039). O texto é sempre texto (o React escapa): nunca vira HTML.
const KIND = { novidade: "Novidade", manutencao: "Manutenção", evento: "Evento", aviso: "Aviso" };
const when = (n) => fmtDate(n.starts.slice(0, 10));

function Body({ n }) {
  return (
    <div className="notice-body">
      <p className="notice-head">
        <span className={`notice-kind ${n.kind}`}>{KIND[n.kind] ?? KIND.aviso}</span> <b>{n.title}</b>
        <span className="small muted"> · {when(n)}{n.ended ? " · encerrado" : ""}</span>
      </p>
      <p className="notice-text">{n.text}</p>
    </div>
  );
}

// Início: o quadro de Avisos é sempre o primeiro campo abaixo do nome. O Pacote Fundador (se a conta o vê) fica fixado no
// topo; depois, até 3 avisos não lidos (o servidor escolhe).
export default function HomeNotices({ ctx }) {
  const [st, setSt] = useState(null);
  const [busy, setBusy] = useState(null);
  useEffect(() => { api("notices").then(setSt).catch(() => {}); }, []);
  const read = async (id) => {
    setBusy(id);
    try { setSt(await api("notices", { read: id })); } catch { /* tenta de novo no próximo clique */ }
    setBusy(null);
  };
  return (
    <section className="panel notices" aria-labelledby="notices-title">
      <h2 id="notices-title"><Glyph id="alert" size={16} /> Avisos</h2>
      <FounderBanner ctx={ctx} pinned />
      {st?.home.map((n) => (
        <article key={n.id} className="notice with-action">
          <Body n={n} />
          <button type="button" className="small" disabled={busy === n.id} onClick={() => read(n.id)}
            aria-label={`Entendi: ${n.title}`}>Entendi</button>
        </article>
      ))}
      {st && !st.home.length && !(ctx.me.founder?.offer && !ctx.touring) && <p className="small muted notices-empty">Nenhum aviso novo.</p>}
      <a className="small notices-all" href="#/avisos">Ver todos os avisos</a>
    </section>
  );
}

// #/avisos: tudo o que já começou, do mais novo para o mais antigo. Só leitura.
export function NoticesPage() {
  const [list, setList] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => { api("notices").then((st) => setList(st.history)).catch((e) => setError(e.message)); }, []);
  return (
    <div className="grid notices-page">
      <h1 style={{ margin: 0 }}>Avisos</h1>
      {error && <div className="error">{error}</div>}
      {!list && !error && <p className="muted">Carregando…</p>}
      {list?.length === 0 && <p className="muted">Ainda não há aviso.</p>}
      {list?.map((n) => <article key={n.id} className="panel notice"><Body n={n} /></article>)}
      <a className="small notices-all" href="#/log">Ver o Log de patches</a>
    </div>
  );
}
