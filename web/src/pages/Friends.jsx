import { useEffect, useState } from "react";
import { api } from "../api.js";
import "../account.css";

const GROUPS = [
  ["friends", "Amigos", [["remove", "Remover"], ["block", "Bloquear"]]],
  ["incoming", "Pedidos recebidos", [["accept", "Aceitar"], ["decline", "Recusar"], ["block", "Bloquear"]]],
  ["outgoing", "Pedidos enviados", [["cancel", "Cancelar"]]],
  ["blocked", "Bloqueados", [["unblock", "Desbloquear"]]],
];

export default function Friends() {
  const [data, setData] = useState(null);
  const [nick, setNick] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let active = true;
    api("friends").then((value) => { if (active) setData(value); })
      .catch((err) => { if (active) setError(err.message); });
    return () => { active = false; };
  }, []);

  async function change(action, target) {
    setBusy(true);
    setError("");
    try {
      await api("friends/change", { action, ...target });
      if (target.nick) setNick("");
      setData(await api("friends"));
    } catch (err) { setError(err.message); }
    finally { setBusy(false); }
  }

  return <div className="grid social-page">
    <h1>Amigos</h1>
    <form className="panel grid" onSubmit={(event) => { event.preventDefault(); change("request", { nick }); }}>
      <label htmlFor="friend-nick">Nick do jogador</label>
      <div className="social-row">
        <input id="friend-nick" value={nick} maxLength={16} onChange={(event) => setNick(event.target.value)} />
        <button disabled={busy || !nick.trim()} type="submit">Enviar pedido</button>
        <button disabled={busy || !nick.trim()} type="button" onClick={() => change("block", { nick })}>Bloquear</button>
      </div>
    </form>
    {error && <p className="error" role="alert">{error}</p>}
    {!data && !error && <p role="status">Carregando amigos…</p>}
    {data && GROUPS.map(([key, title, actions]) => <section className="panel grid" key={key}>
      <h2>{title}</h2>
      {data[key].length ? <ul className="social-list">
        {data[key].map(({ id, nick: name }) => <li className="social-row" key={id}>
          {key !== "blocked" && name ? <a href={`#/perfil/${encodeURIComponent(name)}`}>{name}</a> : <span>{name || "Sem nick"}</span>}
          <div className="social-row">{actions.map(([action, label]) =>
            <button type="button" key={action} disabled={busy} onClick={() => change(action, { target_id: id })}>{label}</button>)}</div>
        </li>)}
      </ul> : <p className="muted">Lista vazia.</p>}
    </section>)}
  </div>;
}
