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
import Challenge from "./Challenge.jsx";
import ChallengeModal from "./ChallengeModal.jsx";
import { relativeLevel } from "../powerLevel.js";
import { onceKeeper } from "../battle/unseen.js";
import { NO_ATTACK_DECK, attackDecks } from "../defense.js";
import { nextStageOf, visibleCircuits, visibleStages } from "../careerRegion.js";
import RegionPicker from "../RegionPicker.jsx";
import { CircuitEmblem } from "../CareerArt.jsx";
import { reducedMotion } from "../ownArt.js";

// Caminho até o TI em fases (PLAN-DOTA86-070), bot fixo por etapa, mostrado antes (SPEC-DOTA86-005).
const STATUS = { cleared: "vencida", next: "próxima", locked: "bloqueada" };

const pw = (x) => Math.round(x).toLocaleString("pt-BR");

function CareerReward({ match }) {
  const card = match?.rewards?.career_reward_card;
  const starter = match?.rewards?.pronet_starter;
  if (starter || card) return <div className="panel ok">
    {starter && <p>Você concluiu o Pro Net. <a href="#/decks">Meu time do Pro Net</a> já está salvo com suas próprias cartas.</p>}
    {card && <p>Prêmio da competição: <b>{card.name}</b> ({card.rarity}) entrou na coleção.</p>}
  </div>;
  if (match?.rewards?.career_reward_card_unavailable) return <div className="panel muted">Você já tem todas as cartas elegíveis desta competição; recebeu as recompensas normais.</div>;
  return null;
}

function Stage({ s, tactics, myPower, selected, onSelect, firstClear }) {
  const cls = `stage ${s.status}${selected ? " sel" : ""}${s.final ? " final" : ""}`;
  const level = relativeLevel(myPower, s.power);
  return (
    <button className={cls} disabled={s.status === "locked"} onClick={() => onSelect(s.stage)} aria-pressed={selected}>
      <span className="small muted">
        {s.status === "cleared" && <Glyph id="shield-ok" size={12} />} {s.index}/{s.of}{s.final ? " · final" : ""} · {STATUS[s.status]}
      </span>
      <b className={`pve-opponent-name ${level.tone}`}>{s.final && <Glyph id="throne" size={14} label="Etapa final" />} {s.team ?? "Sem time"}</b>
      <span className="small">{tactics[s.tactic] ?? s.tactic} · até {RARITY_LABEL[s.rarity]} · nível {s.level}</span>
      <span className="small">Bot <b>{pw(s.power)}</b>{myPower ? <span className="muted"> · você {pw(myPower)}</span> : null}</span>
      <span className={`small pve-level ${level.tone}`}><b aria-hidden="true">{level.icon}</b> {level.label}</span>
      {s.status !== "cleared" && firstClear && (firstClear.points > 0 || firstClear.fragments > 0) && (
        <span className="small muted">1ª vitória: +{firstClear.points} Pontos · +{firstClear.fragments} Fragm.</span>
      )}
      {s.status !== "cleared" && s.final && <span className="small ok">Fechar a competição pode garantir uma carta do roster.</span>}
    </button>
  );
}

// Confronto (bíblia §1.1: você à esquerda em verde, adversário à direita em vermelho).
function Matchup({ decks, deck, setDeck, powers, current, total, tactics, busy, onPlay, today, afterCap }) {
  const mine = powers[deck];
  const share = mine ? (100 * mine) / (mine + current.power) : 50;
  const level = relativeLevel(mine, current.power);
  return (
    <div className="panel pve-match" data-guide="pve.matchup">
      <div className="pve-side you">
        <span className="pve-who"><Glyph id="shield-ok" size={14} /> Você</span>
        {decks.length ? <select value={deck} onChange={(e) => setDeck(e.target.value)} aria-label="Deck">
          {decks.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
        </select> : <span>Formação do Pro Net</span>}
        <span className="pve-pw">{mine ? pw(mine) : "—"}</span>
        <span className="small muted">poder do deck</span>
      </div>
      <div className="pve-center">
        <span className="small muted">{current.circuit_name} · desafio {current.index}/{current.of}</span>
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
        <button className="primary career-action career-action--play" data-guide="pve.challenge" disabled={busy || (!deck && !current.training_deck) || current.status === "locked"} onClick={onPlay}>
          <Glyph id="swords" size={16} /> {busy ? "Jogando…" : !deck && current.training_deck ? "Jogar Pro Net" : "Desafiar"}
        </button>
      </div>
      <div className="pve-side them">
        <span className="pve-who"><b className={`pve-opponent-name ${level.tone}`}>{current.team ?? "Time sem carta"}</b> <Glyph id="shield-broken" size={14} /></span>
        <span className={`pve-level ${level.tone}`}><b aria-hidden="true">{level.icon}</b> Nível relativo: {level.label}</span>
        <span className="small">{tactics[current.tactic] ?? current.tactic} · até {RARITY_LABEL[current.rarity]} · nível {current.level}</span>
        <span className="pve-pw">{pw(current.power)}</span>
        <span className="small muted pve-heroes">{current.heroes.join(" · ")}</span>
      </div>
    </div>
  );
}

export default function Pve({ ctx, home, onHomeClose }) {
  const { cat, refresh } = ctx;
  const [decks, setDecks] = useState(() => home?.decks ?? []);
  const [deck, setDeck] = useState(() => home ? String(home.deckId ?? home.decks[0]?.id ?? "") : "");
  const [powers, setPowers] = useState({});
  const [guarding, setGuarding] = useState(false);              // há deck salvo, mas ele é a defesa (PLAN-DOTA86-067)
  const [data, setData] = useState(() => home?.circuits ?? null);
  const [stage, setStage] = useState(() => home?.target.stage ?? null);
  const [preparing, setPreparing] = useState(() => home?.target ?? null);
  const [trainingDraft, setTrainingDraft] = useState(null);
  const once = useRef(onceKeeper()).current;                    // chave de idempotência do pedido de partida
  const fromHome = useRef(null);
  const resumeBattle = useRef(false);
  const [match, setMatch] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [shown, setShown] = useState(0);
  const [replayDone, setReplayDone] = useState(false);
  const [battleView, setBattleView] = useState(null);           // janela da batalha: null | "live" | "result"
  const pending = useRef(null);                                 // o que só atualiza quando a batalha termina
  const [expanded, setExpanded] = useState(() => new Set());     // circuitos concluídos que o jogador abriu
  const [picking, setPicking] = useState(false);                // painel de troca de região
  const timer = useRef(null);
  const replayRef = useRef(null);
  const matchupRef = useRef(null);

  const loadCircuits = async () => {
    const d = await api("pve/circuits");
    setData(d);
    return d;
  };

  useEffect(() => {
    if (home) return () => clearInterval(timer.current);
    let active = true;
    const query = new URLSearchParams(window.location.hash.split("?")[1]);
    const requested = Number(query.get("preparar"));
    (async () => {
      const all = await api("decks");
      const ds = attackDecks(all);                              // o deck da defesa não é opção de ataque
      if (!active) return;
      setDecks(ds);
      setGuarding(all.length > ds.length);
      const lastDeck = ds.find((d) => String(d.id) === savedDeck()) ?? ds[0];
      const [pvs, c] = await Promise.all([
        Promise.all(ds.map((d) => api(`decks/${d.id}/preview`).catch(() => null))),
        loadCircuits(),
      ]);
      if (!active) return;
      setPowers(Object.fromEntries(ds.map((d, i) => [d.id, pvs[i]?.potenciais.poder_efetivo]).filter(([, v]) => v != null)));
      const target = visibleStages(c).find((s) => s.stage === requested && s.status !== "locked");
      const chosen = (target && ds.find((d) => String(d.id) === query.get("deck"))) || lastDeck;
      if (chosen) setDeck(String(chosen.id));
      setStage(target?.stage ?? nextStageOf(c)?.stage ?? null);
      if (target && (chosen || target.training_deck)) {
        fromHome.current = target.stage;
        setPreparing(target);
      }
    })().catch((e) => { if (active) setError(e.message); });
    return () => { active = false; clearInterval(timer.current); };
  }, []);

  useEffect(() => {
    if (!preparing?.training_deck) return undefined;
    let active = true;
    const stage = preparing.stage;
    const path = `pve/pronet/${stage}`;
    api(path).then(
      ({ deck, loans }) => { if (active) setTrainingDraft({ stage, path, deck, loans }); },
      (failure) => { if (active) setTrainingDraft({ stage, error: failure.message }); },
    );
    return () => { active = false; };
  }, [preparing]);

  // Nada na página revela o resultado antes de a batalha terminar, ser pulada, fechada ou abandonada (SPEC-023).
  const reveal = () => { const f = pending.current; pending.current = null; f?.(); };
  useEffect(() => reveal, []);                                  // saiu da tela no meio da batalha

  const play = async (chosen, target, provisional) => {
    setBusy(true);
    setError("");
    try {
      const selection = provisional ? { draft: chosen } : { deck: chosen.id };
      let m;
      try { m = await api("pve/battle", { ...selection, stage: target.stage, nonce: once.take(`${selection.deck ?? "rascunho"}:${target.stage}`) }); } catch (failure) { once.settle(failure); throw failure; }
      once.settle();
      const deckId = m.rewards.pronet_starter ?? (provisional ? null : chosen.id);
      if (deckId) {
        setDeck(String(deckId));
        saveDeck(String(deckId));
      }
      setStage(target.stage);
      setPreparing(null);
      if (fromHome.current) {
        fromHome.current = null;
        ctx.go("pve");
      }
      clearInterval(timer.current);
      setShown(0);
      setReplayDone(false);
      reveal();
      setMatch(m);
      const update = async () => {
        const c = await loadCircuits();
        if (m.rewards.pronet_starter) setDecks(attackDecks(await api("decks")));
        if (m.rewards.advanced || m.rewards.first_clear) setStage(nextStageOf(c)?.stage ?? target.stage);
        await refresh();
      };
      if (m.replay?.version === 2) {                            // partida por lutas: abre a janela
        pending.current = () => update().catch((e) => setError(e.message));
        setBattleView("live");
      } else update().catch((e) => setError(e.message));
    } finally { setBusy(false); }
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
    if (match && match.replay?.version !== 2) replayRef.current?.scrollIntoView({ behavior: reducedMotion() ? "instant" : "smooth", block: "start" });
  }, [match]);

  const pickRegion = async (region) => {
    if (region === data.region) { setPicking(false); return; }
    setBusy(true);
    setError("");
    try {
      const c = await api("pve/region", { region });
      reveal();
      setMatch(null);
      setBattleView(null);
      setExpanded(new Set());
      setData(c);
      setStage(nextStageOf(c)?.stage ?? null);
      setPicking(false);
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  };
  const myPower = powers[deck];
  const circuits = visibleCircuits(data);
  const stages = visibleStages(data);
  const current = stages.find((s) => s.stage === stage);
  const circuit = circuits.find((c) => c.stages.some((s) => s.stage === stage));
  const battle = match?.replay?.version === 2;
  const endBattle = () => { setReplayDone(true); reveal(); };
  const closeBattle = () => {
    setBattleView(null);
    endBattle();
    onHomeClose?.();
  };
  const prepare = (target = current) => {
    if (!target || target.status === "locked" || (!deck && !target.training_deck) || busy) return;
    resumeBattle.current = !!battleView;
    if (battleView) { setBattleView(null); endBattle(); }
    setPreparing(target);
  };
  const rematch = stages.find((s) => s.stage === match?.stage) ?? current;
  const nextStage = nextStageOf(data);
  const advanced = !!(match?.rewards.advanced || match?.rewards.first_clear) && !!nextStage;
  const resultTarget = advanced ? nextStage : rematch;
  const actions = match && (
    <>
      {resultTarget && resultTarget.status !== "locked" && (
        <button className="primary career-action career-action--play" disabled={busy} onClick={() => prepare(resultTarget)}>
          <Glyph id="swords" size={16} />{" "}
          {advanced ? `Desafiar a próxima etapa (${nextStage.index}/${nextStage.of})` : match.won ? "Jogar de novo" : "Tentar de novo"}
        </button>
      )}
      {match.casual && !battle && <a className="small" href={`#/pve?partida=${match.id}`}>Abrir no console</a>}
      {home ? <button className="ghost small" onClick={closeBattle}>Voltar ao Início</button> : (
        <button className="ghost small" onClick={() => { if (battle) closeBattle(); matchupRef.current?.scrollIntoView({ behavior: reducedMotion() ? "instant" : "smooth" }); }}>Ver o circuito</button>
      )}
    </>
  );
  const cancelPreparation = () => {
    setPreparing(null);
    setTrainingDraft(null);
    if (resumeBattle.current) setBattleView("result");
    else if (home && !match) onHomeClose();
    else if (fromHome.current) { fromHome.current = null; ctx.go("inicio"); }
    resumeBattle.current = false;
  };
  const training = preparing?.training_deck && trainingDraft?.stage === preparing.stage ? trainingDraft : null;
  const preparationTip = preparing?.stage === 10040 && !decks.length
    ? "Ao vencer, suas cartas próprias e os empréstimos escolhidos para preencher as lacunas formam seu primeiro deck."
    : preparing?.index === 1 ? preparing.tip : undefined;
  const challenge = preparing && (preparing.training_deck && !training?.deck ? (
    <ChallengeModal titleId="pronet-loading-title" onClose={cancelPreparation}>
      <div className="panel grid">
        <h2 id="pronet-loading-title">Preparar desafio</h2>
        {training?.error ? <p className="error" role="alert">{training.error}</p> : <p role="status">Sorteando formação do Pro Net…</p>}
        <button type="button" onClick={cancelPreparation}>Voltar</button>
      </div>
    </ChallengeModal>
  ) : (
    <Challenge ctx={ctx} decks={training ? [training.deck, ...decks] : decks} selected={deck || training?.deck.id}
      mode={`${preparing.circuit_name} · Etapa ${preparing.index}/${preparing.of}`} opponent={preparing.team ?? "Time sem carta"}
      opponentDetails={cat.tactics[preparing.tactic] ?? preparing.tactic}
      opponentHeroes={preparing.hero_ids ?? []} opponentPros={preparing.pros} opponentPower={preparing.power}
      training={training} tip={preparationTip}
      career
      onCancel={cancelPreparation}
      onSaved={(saved, power) => {
        setDecks((list) => list.map((d) => d.id === saved.id ? saved : d));
        setPowers((values) => ({ ...values, [saved.id]: power }));
      }}
      onStart={(chosen, provisional) => play(chosen, preparing, provisional)} />
  ));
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
  const fightOverlay = battle && battleView && (
    <BattleOverlay match={match} cat={cat} startAtEnd={battleView === "result"} onFinish={endBattle} onClose={closeBattle}
      quick={!!ctx.me.perks?.includes("replay_fast")} short={!!match.rewards?.repeat}
      actions={actions} extra={<>{chests}<CareerReward match={match} /></>} />
  );
  if (home) return (
    <>
      {challenge}
      {fightOverlay}
      {match && !battle && !preparing && (
        <ChallengeModal titleId="home-replay-title" onClose={closeBattle}>
          <div className="challenge">
            <header className="challenge-bar row">
              <h2 id="home-replay-title">Batalha contra {match.opponent}</h2>
              <button className="ghost icon" aria-label="Fechar batalha" onClick={closeBattle}><Glyph id="close" size={18} /></button>
            </header>
            <div className="grid challenge-scroll" data-guide="pve.result">
              <Replay key={match.id} match={match} onDone={() => setReplayDone(true)} actions={actions} />
              {chests}
              <CareerReward match={match} />
            </div>
          </div>
        </ChallengeModal>
      )}
    </>
  );
  if (data && !data.region) return (
    <div className="grid">
      <div className="row page-head"><h1 style={{ margin: 0 }}>Modo Carreira</h1><HelpLink ctx={ctx} place="pve" /></div>
      {error && <div className="error">{error}</div>}
      <RegionPicker regions={data.regions} busy={busy} onPick={pickRegion} />
    </div>
  );
  return (
    <div className="grid">
      {challenge}
      <div className="row page-head"><h1 style={{ margin: 0 }}>Modo Carreira</h1><HelpLink ctx={ctx} place="pve" />
        {data && <button type="button" className="small pve-region-switch" data-guide="pve.region" aria-expanded={picking}
          onClick={() => setPicking((open) => !open)}>Região: <b>{data.region}</b> · Trocar</button>}
      </div>
      {error && <div className="error">{error}</div>}
      {picking && <RegionPicker regions={data.regions} active={data.region} busy={busy} onPick={pickRegion} onClose={() => setPicking(false)} />}
      <div ref={matchupRef}>
      {!data && !error ? <Skeleton lines={6} /> : decks.length === 0 && !current?.training_deck ? (
        guarding ? <p data-no-attack-deck>{NO_ATTACK_DECK} <a href="#/decks">Abrir Decks</a> · <a href="#/pvp">Abrir o Competitivo</a></p> : ctx.me.starter?.left > 0
          ? <p>Primeiro abra o seu pacote inicial na <a href="#/loja">Loja</a>. Depois monte o time em <a href="#/decks">Decks</a>.</p>
          : <p>Monte um deck primeiro em <a href="#/decks">Decks</a> (o botão "Preencher com a coleção" faz isso em um clique).</p>
      ) : (
        current && <Matchup decks={decks} deck={deck} setDeck={(id) => { setDeck(id); saveDeck(id); }} powers={powers} current={current} total={data.total}
          tactics={cat.tactics} busy={busy} onPlay={() => prepare()} today={ctx.me.today} afterCap={ctx.me.prices.after_cap_mult} />
      )}
      </div>
      {circuit && (
        <ul className="pve-rules small" data-guide="pve.rules">
          {circuit.team_card && <li><Glyph id="shield-ok" size={14} /> Os adversários usam carta de time.</li>}
          <li><Glyph id="shield-ok" size={14} /> 1ª vitória em cada etapa do {circuit.name}:{" "}
            <Coin kind="points" value={circuit.first_clear.points} compact /> <Coin kind="fragments" value={circuit.first_clear.fragments} compact />{" "}
            {circuit.phase === "pro_net" || circuit.phase === "regional" ? "(uma vez por conta, somando todas as regiões)" : "(uma vez)"}</li>
          {(circuit.id === "pro_net" || circuit.team_card) &&
            <li><Glyph id="throne" size={14} /> Fechar cada competição garante uma carta elegível do roster.</li>}
          {circuit.circuit_clear.chests > 0 && <li><Glyph id="throne" size={14} /> Fechar o circuito: {circuit.circuit_clear.chests} baú(s) e{" "}
            <Coin kind="fragments" value={circuit.circuit_clear.fragments} compact /></li>}
          <li><Glyph id={circuit.wear ? "gear-broken" : "shield-ok"} size={14} />{" "}
            {circuit.wear ? "As partidas gastam a durabilidade dos itens comprados." : "Este circuito não gasta durabilidade."}</li>
          <li className="muted">Repetir etapas vencidas rende a recompensa normal, com o limite diário.</li>
          <li className="muted">Após a cota, etapas já vencidas rendem menos e não desgastam itens.</li>
        </ul>
      )}
      {match && !battle && (
        <div className="panel" ref={replayRef} data-guide="pve.result">
          <Replay key={match.id} match={match} onDone={() => setReplayDone(true)} actions={actions} />
          {chests}
          <CareerReward match={match} />
        </div>
      )}
      {battle && (
        <div className="panel row" data-guide="pve.result" style={{ justifyContent: "space-between" }}>
          <span>Última batalha contra <b>{match.opponent}</b></span>
          <button type="button" onClick={() => setBattleView("result")}>Ver resultado</button>
        </div>
      )}
      {fightOverlay}
      <div className="small pve-level-legend" role="note">
        Comparação do Power Deck (sinal aproximado, não chance de vitória):{" "}
        <span className="pve-level far-below"><b>↓↓</b> muito mais fraco</span> ·{" "}
        <span className="pve-level below"><b>↓</b> abaixo</span> ·{" "}
        <span className="pve-level above"><b>↑</b> um pouco mais forte</span> ·{" "}
        <span className="pve-level far-above"><b>↑↑</b> muito mais forte</span>
      </div>
      {circuits.length > 0 && (
        <ol className="pve-path small" aria-label="Caminho até o TI">
          {circuits.map((c) => (
            <li key={c.id} className={c.cleared ? "cleared" : c.locked ? "locked" : "open"}>
              <b>{c.name}</b>
              <span>{c.stages.filter((s) => s.status === "cleared").length}/{c.stages.length}
                {c.cleared ? " · concluído" : c.locked ? " · bloqueada" : " · em andamento"}</span>
            </li>
          ))}
        </ol>
      )}
      {circuits.map((c) => ((c.cleared || c.locked) && !expanded.has(c.id) && !c.stages.some((s) => s.stage === stage)) ? (
        <div className="panel row" key={c.id} style={{ justifyContent: "space-between" }}>
          <div className="circuit-heading"><CircuitEmblem circuitId={c.phase ?? c.id} /><h3 style={{ margin: 0 }}>{c.name}{c.id === "pro_net" && ` · ${data.region}`}{" "}
            <span className={`small ${c.cleared ? "ok" : "muted"}`}>· {c.cleared ? "concluído" : "bloqueada"}</span></h3></div>
          <span className="row"><span className="small muted">{c.stages.length} etapas</span>
            <button type="button" className="ghost small" onClick={() => setExpanded((e) => new Set([...e, c.id]))}>Ver etapas</button></span>
        </div>
      ) : (
        <div className="panel" key={c.id}>
          <div className="row" style={{ justifyContent: "space-between" }}>
            <div className="circuit-heading"><CircuitEmblem circuitId={c.phase ?? c.id} /><h3 style={{ margin: 0 }}>{c.name}{c.id === "pro_net" && ` · ${data.region}`} {c.cleared && <span className="ok small">· concluído</span>}</h3></div>
            <span className="small muted">{c.stages.filter((s) => s.status === "cleared").length}/{c.stages.length}</span>
          </div>
          {c.locked && (
            <p className="small muted">
              {c.phase === "regional" ? "Conclua o Pro Net para liberar o Campeonato Regional."
                : "Conclua a fase anterior para liberar esta."}
            </p>
          )}
          <div className="ladder pve-trail" data-guide="pve.trail">
            {c.stages.map((s) => (
              <Stage key={s.stage} s={s} tactics={cat.tactics} myPower={myPower} selected={s.stage === stage} onSelect={setStage}
                firstClear={s.first_clear ?? c.first_clear} />
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
