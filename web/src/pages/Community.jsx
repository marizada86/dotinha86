import { useEffect, useState } from "react";
import { api } from "../api.js";
import { splitNotices } from "../community.js";
import { FounderBanner } from "../Founder.jsx";
import { NoticeBody, NoticesPage } from "../Notices.jsx";
import PollCard from "../PollCard.jsx";

// #/comunidade (PLAN-DOTA86-068): fixados, votações abertas, avisos e encerradas. Com a Comunidade desligada, a rota
// (e #/avisos) mostra a página de Avisos de antes.
export default function Community({ ctx }) {
  return ctx.me.community ? <Board ctx={ctx} /> : <NoticesPage ctx={ctx} />;
}

function Board({ ctx }) {
  const [polls, setPolls] = useState(null);
  const [notices, setNotices] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(null);

  useEffect(() => {
    api("community").then(setPolls).catch((e) => setError(e.message));
    api("notices").then((st) => setNotices(splitNotices(st.history))).catch((e) => setError(e.message));
  }, []);

  const vote = async (poll, option) => {
    if (poll.mine === option) return;
    setBusy(poll.id);
    setError("");
    try {
      setPolls(await api(`community/polls/${poll.id}/vote`, { option }));
      ctx.notify("Voto registrado.");
      await ctx.refresh();
    } catch (e) {
      setError(e.message);
      api("community").then(setPolls).catch(() => {});       // pode ter encerrado com a tela aberta
    }
    setBusy(null);
  };

  return (
    <div className="grid community">
      <h1 style={{ margin: 0 }}>Comunidade</h1>
      <p className="muted" style={{ margin: 0 }}>
        Avisos e votações. A votação orienta a equipe; a decisão final é da equipe Marizverso.
      </p>
      {error && <div className="error" role="alert">{error}</div>}

      <FounderBanner ctx={ctx} pinned />
      {notices?.pinned.map((n) => <article key={n.id} className="panel notice"><NoticeBody n={n} fixed /></article>)}

      <h2>Votações abertas</h2>
      {!polls && !error && <p className="muted">Carregando…</p>}
      {polls && !polls.can_vote && <p className="muted">Escolha um nick para votar.</p>}
      {polls?.open.length === 0 && <p className="muted">Nenhuma votação aberta agora.</p>}
      {polls?.open.map((p) => (
        <PollCard key={p.id} poll={p} cat={ctx.cat} busy={busy === p.id}
          onVote={polls.can_vote ? (option) => vote(p, option) : null} />
      ))}

      <h2>Avisos</h2>
      {notices?.others.length === 0 && <p className="muted">Nenhum outro aviso.</p>}
      {notices?.others.map((n) => <article key={n.id} className="panel notice"><NoticeBody n={n} /></article>)}

      {polls?.closed.length > 0 && (
        <>
          <h2>Votações encerradas</h2>
          {polls.closed.map((p) => <PollCard key={p.id} poll={p} cat={ctx.cat} />)}
        </>
      )}
      <p className="row small">
        <a className="notices-all" href="#/log">Ver o Log de patches</a>
        <a className="notices-all" href="#/pedidos">Pedir personagem</a>
      </p>
    </div>
  );
}
