import { useEffect, useState } from "react";
import { api } from "../api.js";
import { communityTab, splitNotices } from "../community.js";
import { FounderBanner } from "../Founder.jsx";
import { NoticeBody, NoticesPage } from "../Notices.jsx";
import PollCard from "../PollCard.jsx";
import { Tabs } from "../ui.jsx";
import Wall from "../Wall.jsx";

// #/comunidade (PLAN-DOTA86-068): fixados, votações abertas, avisos e encerradas. Com a Comunidade desligada, a rota
// (e #/avisos) mostra a página de Avisos de antes. Com o Mural ligado (PLAN-DOTA86-071), os fixados ficam acima de duas
// abas: Mural e Equipe.
export default function Community({ ctx }) {
  return ctx.me.community ? <Board ctx={ctx} /> : <NoticesPage ctx={ctx} />;
}

function Board({ ctx }) {
  const [polls, setPolls] = useState(null);
  const [notices, setNotices] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(null);
  const wall = Boolean(ctx.me.community.posts);
  const [tab, setTab] = useState(() => communityTab(window.location.hash));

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

  const team = (
    <>
      <p className="muted" style={{ margin: 0 }}>
        Avisos e votações. A votação orienta a equipe; a decisão final é da equipe Marizverso.
      </p>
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
    </>
  );

  return (
    <div className="grid community">
      <h1 style={{ margin: 0 }}>Comunidade</h1>
      {error && <div className="error" role="alert">{error}</div>}

      <FounderBanner ctx={ctx} pinned />
      {notices?.pinned.map((n) => <article key={n.id} className="panel notice"><NoticeBody n={n} fixed /></article>)}

      {wall ? (
        <>
          <Tabs label="Seções da Comunidade" value={tab} onChange={setTab}
            tabs={[{ id: "mural", label: "Mural" }, { id: "equipe", label: "Equipe", count: ctx.me.community.pending || null }]} />
          {/* as duas ficam montadas: trocar de aba não perde o post que está sendo escrito */}
          <div role="tabpanel" aria-label="Mural" className="community-pane" hidden={tab !== "mural"}><Wall ctx={ctx} /></div>
          <div role="tabpanel" aria-label="Equipe" className="community-pane" hidden={tab !== "equipe"}>{team}</div>
        </>
      ) : team}

      <p className="row small">
        <a className="notices-all" href="#/log">Ver o Log de patches</a>
        <a className="notices-all" href="#/pedidos">Pedir personagem</a>
      </p>
    </div>
  );
}
