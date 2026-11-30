import { useEffect, useState } from "react";
import { api } from "../api.js";
import Replay from "../Replay.jsx";

export default function Matches() {
  const [list, setList] = useState([]);
  const [open, setOpen] = useState(null);
  const [error, setError] = useState("");

  const show = async (id) => {
    try { setOpen(await api(`matches/${id}`)); } catch (e) { setError(e.message); }
  };
  useEffect(() => {
    api("matches").then(setList).catch((e) => setError(e.message));
    const wanted = Number(window.location.hash.split("?")[1]);
    if (wanted) show(wanted);
  }, []);

  return (
    <div className="grid">
      <h1>Partidas</h1>
      {error && <div className="error">{error}</div>}
      <div className="panel">
        {list.length === 0 ? <p className="muted">Nenhuma partida ainda.</p> : (
          <table>
            <thead><tr><th>Quando</th><th>Adversário</th><th>Resultado</th><th>Recompensa</th><th /></tr></thead>
            <tbody>
              {list.map((m) => (
                <tr key={m.id}>
                  <td className="small">{new Date(m.created).toLocaleString("pt-BR")}</td>
                  <td>{m.opponent}</td>
                  <td className={m.won ? "ok" : "bad"}>{m.won ? "Vitória" : "Derrota"} · {m.reason === "throne" ? "trono" : "barra"} ({m.ended_phase})</td>
                  <td className="small">+{m.rewards.points} P · +{m.rewards.fragments} F</td>
                  <td><button onClick={() => show(m.id)}>Replay</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
      {open && <div className="panel"><Replay key={open.id} match={open} /></div>}
    </div>
  );
}
