import { useEffect, useRef, useState } from "react";
import Card from "../Card.jsx";
import Replay from "../Replay.jsx";
import BattleOverlay from "../battle/BattleOverlay.jsx";
import { RARITY_LABEL, api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { Coin, Skeleton } from "../ui.jsx";
import "../play.css";
import HelpLink from "../guide/HelpLink.jsx";
import { saveDeck, savedDeck } from "../deckPower.jsx";

// Circuito PvE em escada (SPEC-DOTA86-005): 5 circuitos × 5 etapas, bot fixo por etapa, mostrado antes.
const STATUS = { cleared: "vencida", next: "próxima", locked: "bloqueada" };

const pw = (x) => Math.round(x).toLocaleString("pt-BR");

function Stage({ s, tactics, myPower, selected, onSelect, firstClear }) {
  const cls = `stage ${s.status}${selected ? " sel" : ""}${s.final ? " final" : ""}`;
  return (
    <button className={cls} disabled={s.status === "locked"} onClick={() => onSelect(s.stage)} aria-pressed={selected}>
      <span className="small muted">
        {s.status === "cleared" && <Glyph id="shield-ok" size={12} />} {s.index}/{s.of}{s.final ? " · final" : ""} · {STATUS[s.status]}
      </span>
      <b>{s.final && <Glyph id="throne" size={14} label="Etapa final" />} {s.team ?? "Sem time"}</b>
      <span className="small">{tactics[s.tactic] ?? s.tactic} · até {RARITY_LABEL[s.rarity]} · nível {s.level}</span>
      <span className="small">Bot <b>{pw(s.power)}</b>{myPower ? <span className="muted"> · você {pw(myPower)}</span> : null}</span>
      {s.status !== "cleared" && firstClear && (
        <span className="small muted">1ª vitória: +{firstClear.points} Pontos · +{firstClear.fragments} Fragm.</span>
      )}
    </button>
  );
}

// Confronto (bíblia §1.1: você à esquerda em verde, adversário à direita em vermelho).
function Matchup({ decks, deck, setDeck, powers, current, total, tactics, busy, onPlay, today, afterCap }) {
  const mine = powers[deck];
  const share = mine ? (100 * mine) / (mine + current.power) : 50;
  return (
    <div className="panel pve-match" data-guide="pve.matchup">
      <div className="pve-side you">
        <span className="pve-who"><Glyph id="shield-ok" size={14} /> Você</span>
        <select value={deck} onChange={(e) => setDeck(e.target.value)} aria-label="Deck">
          {decks.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
        </select>
        <span className="pve-pw">{mine ? pw(mine) : "—"}</span>
        <span className="small muted">poder do deck</span>
      </div>
      <div className="pve-center">
        <span className="small muted">Etapa {current.stage}/{total} · {current.circuit_name} {current.index}/{current.of}</span>
        <Glyph id="swords" size={28} />
        <div className="pve-cmp" role="img" aria-label={`Poder: você ${mine ? pw(mine) : "sem deck"}, bot ${pw(current.power)}`}>
          <span className="you" style={{ width: `${share}%` }} />
          <span className="them" style={{ width: `${100 - share}%` }} />
        </div>
        <span className="small muted">O poder é um sinal; táticas e confrontos de herói decidem muita partida.</span>
        {mine && current.power > mine * 1.05 && <a className="small" href="#/combate">O bot está à frente: suba o poder com Treino, Fusão e Reparo na Oficina</a>}
        <span className={`small ${today.full_reward_matches >= today.full_reward_cap ? "bad" : "muted"}`}>
          {today.full_reward_matches >= today.full_reward_cap
            ? `Limite do dia: a recompensa cai para ${Math.round(afterCap * 100)}%`
            : `Recompensa cheia hoje: ${today.full_reward_matches}/${today.full_reward_cap} partidas`}
        </span>
        <button className="primary" data-guide="pve.challenge" disabled={busy || !deck || current.status === "locked"} onClick={onPlay}>
          <Glyph id="swords" size={16} /> {busy ? "Jogando…" : "Desafiar"}
        </button>
      </div>
      <div className="pve-side them">
        <span className="pve-who">{current.team ?? "Time sem carta"} <Glyph id="shield-broken" size={14} /></span>
        <span className="small">{tactics[current.tactic] ?? current.tactic} · até {RARITY_LABEL[current.rarity]} · nível {current.level}</span>
        <span className="pve-pw">{pw(current.power)}</span>
        <span className="small muted pve-heroes">{current.heroes.join(" · ")}</span>
      </div>
    </div>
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
  const [replayDone, setReplayDone] = useState(false);
  const [battleView, setBattleView] = useState(null);           // janela da batalha: null | "live" | "result"
  const pending = useRef(null);                                 // o que só atualiza quando a batalha termina
  const [expanded, setExpanded] = useState(() => new Set());     // circuitos concluídos que o jogador abriu
  const timer = useRef(null);
  const replayRef = useRef(null);
  const matchupRef = useRef(null);

  const loadCircuits = async () => {
    const d = await api("pve/circuits");
    setData(d);
    return d;
  };

  useEffect(() => {
    (async () => {
      const ds = await api("decks");
      setDecks(ds);
      const chosen = ds.find((d) => String(d.id) === savedDeck()) ?? ds[0];     // lembra o deck escolhido
      if (chosen) setDeck(String(chosen.id));
      const [pvs, c] = await Promise.all([
        Promise.all(ds.map((d) => api(`decks/${d.id}/preview`).catch(() => null))),
        loadCircuits(),
      ]);
      setPowers(Object.fromEntries(ds.map((d, i) => [d.id, pvs[i]?.potenciais.poder_efetivo]).filter(([, v]) => v != null)));
      setStage(Math.min(c.cleared + 1, c.total));
    })().catch((e) => setError(e.message));
    return () => clearInterval(timer.current);
  }, []);

  // Nada na página revela o resultado antes de a batalha terminar, ser pulada, fechada ou abandonada (SPEC-023).
  const reveal = () => { const f = pending.current; pending.current = null; f?.(); };
  useEffect(() => reveal, []);                                  // saiu da tela no meio da batalha

  const play = async () => {
    setBusy(true);
    setError("");
    try {
      const m = await api("pve/battle", { deck: Number(deck), stage });
      clearInterval(timer.current);
      setShown(0);
      setReplayDone(false);
      reveal();
      setMatch(m);
      const update = async () => {
        const c = await loadCircuits();
        if (m.rewards.first_clear) setStage(Math.min(c.cleared + 1, c.total));
        await refresh();
      };
      if (m.replay?.version === 2) {                            // partida por lutas: abre a janela
        pending.current = () => update().catch((e) => setError(e.message));
        setBattleView("live");
      } else await update();
    } catch (e) { setError(e.message); setBattleView(null); }
    setBusy(false);
  };

  // Os baús do circuito só se revelam depois do replay (não entregar o resultado antes da hora).
  useEffect(() => {
    if (!replayDone || !match?.chest_cards?.length) return undefined;
    let i = 0;
    clearInterval(timer.current);
    timer.current = setInterval(() => { i += 1; setShown(i); if (i >= match.chest_cards.length) clearInterval(timer.current); }, 380);
    return () => clearInterval(timer.current);
  }, [replayDone, match]);
  useEffect(() => {
    if (match && match.replay?.version !== 2) replayRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, [match]);

  const myPower = powers[deck];
  const current = data?.circuits.flatMap((c) => c.stages).find((s) => s.stage === stage);
  const circuit = data?.circuits.find((c) => c.stages.some((s) => s.stage === stage));
  const battle = match?.replay?.version === 2;
  const endBattle = () => { setReplayDone(true); reveal(); };
  const closeBattle = () => { setBattleView(null); endBattle(); };
  const actions = match && (
    <>
      {current && current.status !== "locked" && (
        <button className="primary" disabled={busy} onClick={play}>
          <Glyph id="swords" size={16} />{" "}
          {match.rewards.first_clear ? `Desafiar a próxima etapa (${current.index}/${current.of})` : match.won ? "Jogar de novo" : "Tentar de novo"}
        </button>
      )}
      {!match.won && <a className="small" href="#/decks">Ajustar o deck</a>}
      {match.casual && !battle && <a className="small" href={`#/pve?partida=${match.id}`}>Abrir no console</a>}
      <button className="ghost small" onClick={() => { if (battle) closeBattle(); matchupRef.current?.scrollIntoView({ behavior: "smooth" }); }}>Ver o circuito</button>
    </>
  );
  const chests = replayDone && match?.chest_cards?.length > 0 && (
    <>
      <h3>Baús do circuito</h3>
      <div className="reveal" data-guide="pve.chests">
        {match.chest_cards.map((c, i) => (
          <div key={c.id} className={`flip ${i < shown ? "shown" : ""}`}><Card cat={cat} card={c} /></div>
        ))}
      </div>
      {shown < match.chest_cards.length && (
        <button onClick={() => { clearInterval(timer.current); setShown(match.chest_cards.length); }}>Mostrar todas</button>
      )}
    </>
  );
  return (
    <div className="grid">
      <div className="row page-head"><h1 style={{ margin: 0 }}>Modo Carreira</h1><HelpLink ctx={ctx} place="pve" /></div>
      {error && <div className="error">{error}</div>}
      <div ref={matchupRef} />
      {!data && !error ? <Skeleton lines={6} /> : decks.length === 0 ? (
        ctx.me.starter?.left > 0
          ? <p>Primeiro abra o seu pacote inicial na <a href="#/loja">Loja</a>. Depois monte o time em <a href="#/decks">Decks</a>.</p>
          : <p>Monte um deck primeiro em <a href="#/decks">Decks</a> (o botão "Preencher com a coleção" faz isso em um clique).</p>
      ) : (
        current && <Matchup decks={decks} deck={deck} setDeck={(id) => { setDeck(id); saveDeck(id); }} powers={powers} current={current} total={data.total}
          tactics={cat.tactics} busy={busy} onPlay={play} today={ctx.me.today} afterCap={ctx.me.prices.after_cap_mult} />
      )}
      {circuit && (
        <ul className="pve-rules small" data-guide="pve.rules">
          <li><Glyph id="shield-ok" size={14} /> 1ª vitória em cada etapa do {circuit.name}:{" "}
            <Coin kind="points" value={circuit.first_clear.points} compact /> <Coin kind="fragments" value={circuit.first_clear.fragments} compact /> (uma vez)</li>
          <li><Glyph id="throne" size={14} /> Fechar o circuito: {circuit.circuit_clear.chests} baú(s) e{" "}
            <Coin kind="fragments" value={circuit.circuit_clear.fragments} compact /></li>
          <li><Glyph id={circuit.wear ? "gear-broken" : "shield-ok"} size={14} />{" "}
            {circuit.wear ? "As partidas gastam a durabilidade dos itens comprados." : "Este circuito não gasta durabilidade."}</li>
          <li className="muted">Repetir etapas vencidas rende a recompensa normal, com o limite diário.</li>
        </ul>
      )}
      {match && !battle && (
        <div className="panel" ref={replayRef} data-guide="pve.result">
          <Replay key={match.id} match={match} onDone={() => setReplayDone(true)} actions={actions} />
          {chests}
        </div>
      )}
      {battle && (
        <div className="panel row" data-guide="pve.result" style={{ justifyContent: "space-between" }}>
          <span>Última batalha contra <b>{match.opponent}</b></span>
          <button type="button" onClick={() => setBattleView("result")}>Ver resultado</button>
        </div>
      )}
      {battle && battleView && (
        <BattleOverlay match={match} cat={cat} startAtEnd={battleView === "result"} onFinish={endBattle} onClose={closeBattle}
          quick={!!ctx.me.perks?.includes("replay_fast")} short={!!match.rewards?.repeat}
          actions={actions} extra={chests} />
      )}
      {data?.circuits.map((c) => (c.cleared && !expanded.has(c.id) && !c.stages.some((s) => s.stage === stage)) ? (
        <div className="panel row" key={c.id} style={{ justifyContent: "space-between" }}>
          <h3 style={{ margin: 0 }}>{c.name} <span className="ok small">· concluído</span></h3>
          <span className="row"><span className="small muted">{c.stages.length}/{c.stages.length}</span>
            <button type="button" className="ghost small" onClick={() => setExpanded((e) => new Set([...e, c.id]))}>Ver etapas</button></span>
        </div>
      ) : (
        <div className="panel" key={c.id}>
          <div className="row" style={{ justifyContent: "space-between" }}>
            <h3 style={{ margin: 0 }}>{c.name} {c.cleared && <span className="ok small">· concluído</span>}</h3>
            <span className="small muted">{c.stages.filter((s) => s.status === "cleared").length}/{c.stages.length}</span>
          </div>
          <div className="ladder pve-trail" data-guide="pve.trail">
            {c.stages.map((s) => (
              <Stage key={s.stage} s={s} tactics={cat.tactics} myPower={myPower} selected={s.stage === stage} onSelect={setStage}
                firstClear={c.first_clear} />
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
