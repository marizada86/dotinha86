import { useEffect, useRef, useState } from "react";
import Card from "../Card.jsx";
import Replay from "../Replay.jsx";
import { RARITY_LABEL, api } from "../api.js";

// Circuito PvE em escada (SPEC-DOTA86-005): 4 circuitos × 5 etapas, bot fixo por etapa, mostrado antes.
const STATUS = { cleared: "vencida", next: "próxima", locked: "bloqueada" };

function Stage({ s, tactics, myPower, selected, onSelect }) {
  const cls = `stage ${s.status}${selected ? " sel" : ""}${s.final ? " final" : ""}`;
  const diff = myPower ? myPower - s.power : null;
  return (
    <button className={cls} disabled={s.status === "locked"} onClick={() => onSelect(s.stage)}>
      <span className="small muted">{s.index}/{s.of}{s.final ? " · final" : ""} · {STATUS[s.status]}</span>
      <b>{s.team ?? "Sem time"}</b>
      <span className="small">{tactics[s.tactic] ?? s.tactic} · até {RARITY_LABEL[s.rarity]} · nível {s.level}</span>
      <span className="small">Poder <b>{s.power}</b>
        {diff !== null && <span className={diff >= 0 ? "ok" : "bad"}> ({diff >= 0 ? "+" : ""}{Math.round(diff)} seu)</span>}
      </span>
    </button>
  );
}

export default function Pve({ ctx }) {
  const { cat, refresh } = ctx;
  const [decks, setDecks] = useState([]);
  const [deck, setDeck] = useState("");
  const [powers, setPowers] = useState({});
  const [data, setData] = useState(null);
  const [stage, setStage] = useState(null);
  const [match, setMatch] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [shown, setShown] = useState(0);
  const timer = useRef(null);

  const loadCircuits = async () => {
    const d = await api("pve/circuits");
    setData(d);
    return d;
  };

  useEffect(() => {
    (async () => {
      const ds = await api("decks");
      setDecks(ds);
      if (ds[0]) setDeck(String(ds[0].id));
      const pw = {};
      for (const d of ds) {
        const pv = await api(`decks/${d.id}/preview`).catch(() => null);
        if (pv) pw[d.id] = pv.potenciais.poder_efetivo;
      }
      setPowers(pw);
      const c = await loadCircuits();
      setStage(Math.min(c.cleared + 1, c.total));
    })().catch((e) => setError(e.message));
    return () => clearInterval(timer.current);
  }, []);

  const play = async () => {
    setBusy(true);
    setError("");
    try {
      const m = await api("pve/battle", { deck: Number(deck), stage });
      setMatch(m);
      clearInterval(timer.current);
      setShown(0);
      if (m.chest_cards?.length) {
        let i = 0;
        timer.current = setInterval(() => { i += 1; setShown(i); if (i >= m.chest_cards.length) clearInterval(timer.current); }, 380);
      }
      const c = await loadCircuits();
      if (m.rewards.first_clear) setStage(Math.min(c.cleared + 1, c.total));
      await refresh();
    } catch (e) { setError(e.message); }
    setBusy(false);
  };

  const myPower = powers[deck];
  const current = data?.circuits.flatMap((c) => c.stages).find((s) => s.stage === stage);
  const circuit = data?.circuits.find((c) => c.stages.some((s) => s.stage === stage));
  return (
    <div className="grid">
      <h1>Circuito PvE</h1>
      {error && <div className="error">{error}</div>}
      {decks.length === 0 ? (
        <p>Monte um deck primeiro em <a href="#/decks">Decks</a> (o botão "Preencher com a coleção" faz isso em um clique).</p>
      ) : (
        <div className="panel row">
          <select value={deck} onChange={(e) => setDeck(e.target.value)}>
            {decks.map((d) => <option key={d.id} value={d.id}>{d.name}{powers[d.id] ? ` · poder ${powers[d.id]}` : ""}</option>)}
          </select>
          {current && (
            <span className="small">
              Etapa {current.stage}/{data.total}: <b>{current.circuit_name} {current.index}/{current.of}</b> contra {current.team ?? "um time sem carta"}
              {" "}({current.heroes.join(", ")})
            </span>
          )}
          <span style={{ flex: 1 }} />
          <button className="primary" disabled={busy || !deck || !current || current.status === "locked"} onClick={play}>
            {busy ? "Jogando…" : "Desafiar"}
          </button>
        </div>
      )}
      {circuit && (
        <p className="small muted">
          1ª vitória em cada etapa do {circuit.name}: +{circuit.first_clear.points} Pontos e +{circuit.first_clear.fragments} Fragmentos
          (uma vez). Fechar o circuito: {circuit.circuit_clear.chests} baú(s) e +{circuit.circuit_clear.fragments} Fragmentos.
          {circuit.wear ? " As partidas gastam a durabilidade dos itens comprados." : " Este circuito não gasta durabilidade."}
          {" "}Repetir etapas vencidas rende a recompensa normal, com o limite diário.
        </p>
      )}
      {match && (
        <div className="panel">
          <Replay key={match.id} match={match} />
          {match.chest_cards?.length > 0 && (
            <>
              <h3>Baús do circuito</h3>
              <div className="reveal">
                {match.chest_cards.map((c, i) => (
                  <div key={c.id} className={`flip ${i < shown ? "shown" : ""}`}><Card cat={cat} card={c} /></div>
                ))}
              </div>
              {shown < match.chest_cards.length && (
                <button onClick={() => { clearInterval(timer.current); setShown(match.chest_cards.length); }}>Mostrar todas</button>
              )}
            </>
          )}
        </div>
      )}
      {data?.circuits.map((c) => (
        <div className="panel" key={c.id}>
          <div className="row" style={{ justifyContent: "space-between" }}>
            <h3 style={{ margin: 0 }}>{c.name} {c.cleared && <span className="ok small">· concluído</span>}</h3>
            <span className="small muted">{c.stages.filter((s) => s.status === "cleared").length}/{c.stages.length}</span>
          </div>
          <div className="ladder">
            {c.stages.map((s) => (
              <Stage key={s.stage} s={s} tactics={cat.tactics} myPower={myPower} selected={s.stage === stage} onSelect={setStage} />
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
