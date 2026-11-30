import { useEffect, useState } from "react";
import { api } from "../api.js";
import Replay from "../Replay.jsx";

const TIERS = [
  [0, "Nível 0 · Iniciante (deck de baú inicial)"],
  [1, "Nível 1 · build completa, cartas Comuns"],
  [2, "Nível 2 · até Raras"],
  [3, "Nível 3 · até Épicas"],
  [4, "Nível 4 · decks completos"],
];

export default function Pve({ ctx }) {
  const { refresh } = ctx;
  const [decks, setDecks] = useState([]);
  const [deck, setDeck] = useState("");
  const [tier, setTier] = useState(0);
  const [match, setMatch] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api("decks").then((ds) => { setDecks(ds); if (ds[0]) setDeck(String(ds[0].id)); }).catch((e) => setError(e.message));
  }, []);

  const play = async () => {
    setBusy(true);
    setError("");
    try {
      setMatch(await api("pve/battle", { deck: Number(deck), tier }));
      await refresh();
    } catch (e) { setError(e.message); }
    setBusy(false);
  };

  return (
    <div className="grid">
      <h1>Jogar PvE</h1>
      {error && <div className="error">{error}</div>}
      {decks.length === 0 ? (
        <p>Monte um deck primeiro em <a href="#/decks">Decks</a>.</p>
      ) : (
        <div className="panel row">
          <select value={deck} onChange={(e) => setDeck(e.target.value)}>
            {decks.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
          </select>
          <select value={tier} onChange={(e) => setTier(Number(e.target.value))}>
            {TIERS.map(([t, l]) => <option key={t} value={t}>{l}</option>)}
          </select>
          <button className="primary" disabled={busy || !deck} onClick={play}>{busy ? "Jogando…" : "Jogar"}</button>
          <span className="small muted">Cada partida desgasta os itens que o deck comprar. Repare no Início ou na Loja de combate.</span>
        </div>
      )}
      {match && <div className="panel"><Replay key={match.id} match={match} /></div>}
    </div>
  );
}
