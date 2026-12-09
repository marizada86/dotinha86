import { useEffect, useState } from "react";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { FounderSeal } from "../Founder.jsx";
import { TitleTag } from "../Title.jsx";
import { planOf } from "../account.js";
import "../account.css";

const fmt = (d) => d.toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit", year: "numeric" });

function planText(me) {
  const plan = planOf(me);
  if (plan.kind === "free") return plan.expired ? `Gratuito (o Dotinha+ venceu em ${fmt(plan.expired)})` : "Gratuito";
  return plan.forever ? "Dotinha+, sem data de vencimento" : `Dotinha+ até ${fmt(plan.until)}`;
}

export default function Profile({ ctx, profileNick }) {
  return profileNick === null || profileNick === undefined
    ? <OwnProfile ctx={ctx} /> : <PublicProfile key={profileNick} ctx={ctx} nick={profileNick} />;
}

function OwnProfile({ ctx }) {
  const { me } = ctx;
  const [email, setEmail] = useState(null);
  useEffect(() => { api("profile").then((r) => setEmail(r.email)).catch(() => {}); }, []);
  return (
    <div className="grid profile-page">
      <h1 style={{ margin: 0 }}>Perfil</h1>
      <section className="panel" aria-label="Sua conta">
        <dl className="profile-list">
          <div><dt>Nick</dt>
            <dd><b>{me.nick || me.username || "sem nick"}</b>
              <button type="button" className="small" data-keeps-panel onClick={ctx.openNick}>Trocar o nick</button></dd></div>
          <div><dt className="journey-heading"><Glyph id="shield-ok" size={20} /> Título</dt>
            <dd>{me.title ? <TitleTag title={me.title} /> : <span className="muted">sem título</span>}
              <a href="#/conquistas">Escolher nas Conquistas</a></dd></div>
          {me.founder?.is && <div><dt>Selo</dt><dd><FounderSeal founder /></dd></div>}
          <div><dt>Plano</dt>
            <dd><span>{planText(me)}</span><a href="#/marizetes">Ver o Dotinha+</a></dd></div>
          {email && <div><dt>E-mail</dt><dd><span>{email}</span>
            <span className="small muted">só você vê; a troca é na conta Marizverso</span></dd></div>}
        </dl>
      </section>
      <Privacy />
      <a href="#/amigos">Gerenciar amigos</a>
      <button type="button" className="ghost profile-out" onClick={ctx.logout}>Sair da conta</button>
    </div>
  );
}

function Privacy() {
  const [visibility, setVisibility] = useState("");
  const [saved, setSaved] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    api("profile/privacy").then((value) => {
      if (active) { setVisibility(value.visibility); setSaved(value.visibility); }
    }).catch((err) => { if (active) setError(err.message); });
    return () => { active = false; };
  }, []);

  async function save(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try { setSaved((await api("profile/privacy/set", { visibility })).visibility); }
    catch (err) { setError(err.message); }
    finally { setBusy(false); }
  }

  return <form className="panel grid social-page" onSubmit={save}>
    <h2>Privacidade</h2>
    <p className="muted">O perfil é público por padrão. Você pode restringir quem vê seu perfil e seus dados no ranking.</p>
    <label className="grid" htmlFor="profile-visibility">Quem pode ver meu perfil</label>
    <div className="social-row">
      <select id="profile-visibility" value={visibility} disabled={busy || !saved} onChange={(event) => setVisibility(event.target.value)}>
        {!saved && <option value="">Indisponível</option>}
        <option value="public">Qualquer jogador</option>
        <option value="friends">Só amigos</option>
        <option value="private">Só eu</option>
      </select>
      <button type="submit" disabled={busy || !saved || saved === visibility}>Salvar privacidade</button>
    </div>
    {error && <p className="error" role="alert">{error}</p>}
  </form>;
}

function PublicProfile({ ctx, nick }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    let active = true;
    if (!/^[A-Za-z0-9_-]{1,16}$/.test(nick)) {
      setError("Perfil indisponível.");
      return;
    }
    api(`profile/player/${nick}`).then((value) => { if (active) setData(value); })
      .catch((err) => { if (active) setError(err.message); });
    return () => { active = false; };
  }, [nick]);

  async function requestFriend() {
    setBusy(true);
    try {
      await api("friends/change", { action: "request", nick: data.nick });
      setFeedback("Pedido enviado.");
    } catch (err) { setFeedback(err.message); }
    finally { setBusy(false); }
  }

  if (!data) return <p role={error ? "alert" : "status"}>{error || "Carregando perfil…"}</p>;
  return <div className="grid profile-page social-page">
    <h1>{data.nick}</h1>
    <section className="panel grid">
      <div className="social-row"><FounderSeal founder={data.founder} /><TitleTag title={data.title} /></div>
      <h2>Competitivo</h2>
      {data.ranked ? <dl className="profile-list">
        <div><dt>Patente</dt><dd>{data.ranked.rank}</dd></div>
        <div><dt>Pontos</dt><dd>{data.ranked.rating.toLocaleString("pt-BR")}</dd></div>
        <div><dt>Vitórias e derrotas</dt><dd>{data.ranked.wins} vitórias · {data.ranked.losses} derrotas</dd></div>
      </dl> : <p className="muted">Sem classificação.</p>}
      <h2>Conquistas</h2>
      {data.achievements.length ? <ul>{data.achievements.map((name, index) => <li key={`${name}-${index}`}>{name}</li>)}</ul>
        : <p className="muted">Nenhuma conquista.</p>}
    </section>
    {ctx.me.nick !== data.nick && <button type="button" disabled={busy || feedback === "Pedido enviado."} onClick={requestFriend}>Enviar pedido de amizade</button>}
    {ctx.me.market && ctx.me.nick !== data.nick && <a href={`#/trocas/${encodeURIComponent(data.nick)}`}>Ver cartas para troca</a>}
    {feedback && <p role="status">{feedback}</p>}
  </div>;
}
