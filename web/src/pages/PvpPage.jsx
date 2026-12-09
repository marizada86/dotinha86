import { useEffect, useRef, useState } from "react";
import { FounderSeal } from "../Founder.jsx";
import Replay from "../Replay.jsx";
import BattleOverlay from "../battle/BattleOverlay.jsx";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import RankMedal from "../RankMedal.jsx";
import { rankLayers } from "../art.js";
import { TitleTag } from "../Title.jsx";
import { LockPanel } from "../Locked.jsx";
import { EmptyState, Skeleton } from "../ui.jsx";
import "../play.css";
import "../career-art.css";
import HelpLink from "../guide/HelpLink.jsx";
import Challenge from "./Challenge.jsx";
import { onceKeeper } from "../battle/unseen.js";
import { NO_ATTACK_DECK, attackDecks } from "../defense.js";
import { OWN, ownSet } from "../ownArt.js";

// Arena PvP (SPEC-DOTA86-008 M2.3). Bíblia §1.1: você à esquerda em verde, adversário à direita em vermelho;
// nenhum estado só por cor (ícone e texto junto, U2). O índice de força vai de 0 a 25 (vitórias contra os 25 bots).
const fmt = (x, d = 1) => Number(x).toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });
const pct = (x) => `${Math.round(x * 100)}%`;
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;

function Lineup({ cat, o }) {
  const team = o.team ? cat.team[o.team]?.name ?? o.team : "Sem carta de time";
  return (
    <>
      <span className="small">{team} · {cat.tactics[o.tactic] ?? o.tactic}</span>
    </>
  );
}

function RatingCard({ cat, me, test }) {
  if (test) {
    return (
      <section className="panel pvp-rating" data-guide="pvp.rating">
        <h3 style={{ margin: 0 }}>Fora do ranking</h3>
        <p className="small muted" style={{ margin: 0 }}>Conta de playtester: os desafios são partidas de teste e não contam no ranking.</p>
      </section>
    );
  }
  if (!me) {
    return (
      <section className="panel pvp-rating" data-guide="pvp.rating">
        <RankMedal cat={cat} size={96} />
        <h3 style={{ margin: 0 }}>Sem patente ainda</h3>
        <p className="small muted" style={{ margin: 0 }}>Sua patente aparece depois da primeira partida contra outro jogador. Todo mundo começa com 1.000.</p>
      </section>
    );
  }
  return (
    <section className="panel pvp-rating" data-guide="pvp.rating">
      <span className="small muted">Sua patente</span>
      <RankMedal cat={cat} rank={me.rank} size={96} />
      <b className="pvp-rank">{!rankLayers(cat, me.rank) && <Glyph id="crown-plus" size={18} />} {me.rank}</b>
      <span className="pvp-num">{fmt(me.rating, 0)}</span>
      <span className="small">{me.pos}º no ranking · {plural(me.wins, "vitória", "vitórias")} e {plural(me.losses, "derrota", "derrotas")} no ataque</span>
      <span className="small muted">Defesa: {plural(me.defense_wins, "vencida", "vencidas")} · {plural(me.defense_losses, "perdida", "perdidas")}</span>
    </section>
  );
}

function Defense({ cat, decks, defense, busy, onSet, onRemove, test }) {
  const [deck, setDeck] = useState("");
  useEffect(() => { setDeck(String(defense?.deck ?? decks[0]?.id ?? "")); }, [defense, decks]);
  return (
    <section className="panel grid pvp-defense" data-guide="pvp.defense">
      <h3 className="battle-art-heading" style={{ margin: 0 }}>
        <img className="battle-heading-art" {...ownSet(OWN.battle.defense)} width="48" height="48" alt="" />
        <span><Glyph id="shield-ok" size={16} /> Sua defesa</span>
      </h3>
      <p className="small muted" style={{ margin: 0 }}>
        {test
          ? "Conta de playtester: a defesa fica congelada como numa conta normal, mas não aparece na busca de outros jogadores."
          : "O deck que outros jogadores desafiam. Fica congelado como está agora e não gasta durabilidade."}
        {" "}Enquanto defendem, essas cartas não lutam em outro lugar, e o Competitivo só abre com a defesa ativa.
      </p>
      {defense ? (
        <div className="pvp-def">
          <span className="pvp-num">{fmt(defense.index)}</span>
          <div className="grid" style={{ gap: 2 }}>
            <span className="small muted">índice de força</span>
            <Lineup cat={cat} o={defense} />
          </div>
        </div>
      ) : <p className="small" style={{ margin: 0 }}><b>Você ainda não tem defesa.</b>{test ? "" : " Sem ela, ninguém pode desafiar você."}</p>}
      <div className="row">
        <select value={deck} onChange={(e) => setDeck(e.target.value)} aria-label="Deck de defesa">
          {decks.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
        </select>
        <button className={defense ? "" : "primary"} disabled={busy || !deck} onClick={() => onSet(Number(deck))}>
          {busy ? "Calculando…" : defense ? "Trocar a defesa" : "Definir como defesa"}
        </button>
        {defense && <button type="button" disabled={busy} onClick={onRemove}>Tirar defesa</button>}
      </div>
    </section>
  );
}

function Opponent({ cat, o, myIndex, busy, onPlay, test, blocked }) {
  const share = 100 * o.expected;
  const tag = o.kind === "bot" ? "bot do circuito · sem ranking" : test ? "jogador · teste, sem ranking" : "jogador · pode valer ranking";
  return (
    <li className="panel pvp-opp">
      <div className="pvp-opp-head">
        <b className="pvp-opp-name">{o.kind === "bot" ? <Glyph id="gear-broken" size={14} /> : <Glyph id="swords" size={14} />} {o.name} <FounderSeal founder={o.founder} /> <TitleTag title={o.title} small /></b>
        <span className={`tag ${o.ranked && !test ? "" : "muted"}`}>{tag}</span>
      </div>
      <Lineup cat={cat} o={o} />
      <div className="pvp-idx small">
        <span className="ok">você {fmt(myIndex)}</span>
        <span className="pve-cmp" role="img" aria-label={`Chance de vitória estimada: ${pct(o.expected)}`}>
          <span className="you" style={{ width: `${share}%` }} />
          <span className="them" style={{ width: `${100 - share}%` }} />
        </span>
        <span className="bad">{fmt(o.index)}</span>
      </div>
      <span className="small muted">Chance estimada de vitória: <b>{pct(o.expected)}</b></span>
      {/* dica própria no invólucro: o title do navegador demora e botão desativado nem sempre o mostra */}
      <span className="pvp-challenge" data-tip={blocked || undefined}>
        <button id={`ranked-challenge-${o.kind}-${o.id}`} className="primary career-action career-action--play" disabled={busy || Boolean(blocked)} aria-describedby={blocked ? "pvp-needs-defense" : undefined} onClick={() => onPlay(o)}><Glyph id="swords" size={16} /> Desafiar</button>
      </span>
    </li>
  );
}

function Ranking({ cat, data }) {
  if (!data) return <Skeleton lines={5} />;
  if (!data.top.length) return <p className="small muted">Ninguém no ranking ainda. A primeira vitória contra outro jogador abre a tabela.</p>;
  return (
    <table className="pvp-table">
      <caption className="sr-only">Ranking do Competitivo: posição, jogador, patente, pontos e vitórias</caption>
      <thead><tr><th scope="col">#</th><th scope="col">Jogador</th><th scope="col">Patente</th><th scope="col">Pontos</th><th scope="col">V–D</th></tr></thead>
      <tbody>
        {data.top.map((r) => (
          <tr key={r.pos} className={r.me ? "me" : ""} aria-current={r.me ? "true" : undefined}>
            <td>{r.pos}</td>
            <td>{r.profile_nick ? <a href={`#/perfil/${encodeURIComponent(r.profile_nick)}`}>{r.name}</a> : r.name}
              {" "}<FounderSeal founder={r.founder} /> <TitleTag title={r.title} small />{r.me && <span className="tag">você</span>}</td>
            {r.hidden ? <td colSpan={3}>—</td> : <>
              <td><span className="pvp-medal"><RankMedal cat={cat} rank={r.rank} size={32} />{r.rank}</span></td>
              <td className="num">{fmt(r.rating, 0)}</td><td className="num">{r.wins}–{r.losses}</td>
            </>}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

// Arena trancada (PLAN-DOTA86-013 D6–D7): mostra a conquista "Pronto para a Arena" com o progresso.
function ArenaLock({ ctx }) {
  const [rank, setRank] = useState(null);
  useEffect(() => { api("pvp/ranking").then(setRank, () => {}); }, []);
  return (
    <div className="grid">
      <h1>Competitivo</h1>
      {ctx.me.locks?.pvp && <LockPanel lock={ctx.me.locks.pvp} ctx={ctx} page="Competitivo" guide="pvp.lock" />}
      <section className="panel grid" data-guide="pvp.ranking">
        <h3 style={{ margin: 0 }}>Ranking</h3>
        <Ranking cat={ctx.cat} data={rank} />
      </section>
    </div>
  );
}

export default function PvpPage({ ctx }) {
  if (!ctx.me.arena) return <ArenaLock ctx={ctx} />;
  return <Arena ctx={ctx} />;
}

function Arena({ ctx }) {
  const { cat, refresh } = ctx;
  const [decks, setDecks] = useState(null);
  const [deck, setDeck] = useState("");
  const [defense, setDefense] = useState(null);
  const [offer, setOffer] = useState(null);
  const [opponent, setOpponent] = useState(null);
  const [rank, setRank] = useState(null);
  const [match, setMatch] = useState(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const once = useRef(onceKeeper()).current;                    // chave de idempotência do pedido de partida
  const replayRef = useRef(null);
  const [battleView, setBattleView] = useState(null);           // janela da batalha: null | "live" | "result"
  const pending = useRef(null);                                 // topo e ranking só atualizam no fim da batalha
  const reveal = () => { const f = pending.current; pending.current = null; f?.(); };
  useEffect(() => reveal, []);                                  // saiu da tela no meio da batalha
  const test = !!ctx.me.playtester;     // PLAN-011 / PT5: todo desafio do playtester é casual

  const loadRank = () => api("pvp/ranking").then(setRank);
  useEffect(() => {
    (async () => {
      const [ds, def] = await Promise.all([api("decks"), api("pvp/defense"), loadRank()]);
      setDecks(ds);
      setDefense(def.defense);
      const first = attackDecks(ds)[0];
      if (first) setDeck(String(first.id));
      const o = await api("pvp/opponents");             // {opponents: null} enquanto não há lista
      if (o.opponents) setOffer(o);
    })().catch((e) => setError(e.message));
  }, []);
  useEffect(() => { if (match && match.replay?.version !== 2) replayRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }, [match]);

  const run = async (label, fn) => {
    setBusy(label);
    setError("");
    try { await fn(); } catch (e) { setError(e.message); }
    setBusy("");
  };
  // a defesa muda quais decks podem atacar: relê a lista e tira da seleção o que virou defesa
  const reloadDecks = async () => {
    const ds = await api("decks");
    setDecks(ds);
    setDeck((current) => String(attackDecks(ds).find((d) => String(d.id) === current)?.id ?? attackDecks(ds)[0]?.id ?? ""));
  };
  const setDef = (id) => run("defense", async () => {
    setDefense(await api("pvp/defense", { deck: id }, "PUT"));
    await reloadDecks();
    ctx.notify("Defesa congelada");
  });
  const removeDef = async () => {
    const sure = await ctx.confirm({ title: "Tirar a defesa?", confirmLabel: "Tirar defesa",
      body: <p>As cartas voltam a lutar. Você sai da lista de oponentes e não joga o Competitivo até definir outra defesa.</p> });
    if (!sure) return;
    await run("defense", async () => {
      await api("pvp/defense", {}, "DELETE");
      setDefense(null);
      setOpponent(null);
      await reloadDecks();
      ctx.notify("Defesa retirada");
    });
  };
  const search = (refreshList) => run("search", async () => {
    setOffer(await api(`pvp/opponents?deck=${deck}${refreshList ? "&refresh=1" : ""}`));
  });
  const play = async (chosen, o) => {
    let m;
    try { m = await api("pvp/battle", { deck: chosen.id, opponent: { kind: o.kind, id: o.id }, nonce: once.take(`${chosen.id}:${o.kind}:${o.id}`) }); } catch (failure) { once.settle(failure); throw failure; }
    once.settle();
    setDeck(String(chosen.id));
    setOpponent(null);
    setError("");
    reveal();
    setMatch(m);
    const update = () => Promise.all([refresh(), loadRank()]);
    if (m.replay?.version === 2) {                              // partida por lutas: abre a janela
      pending.current = () => update().catch((e) => setError(e.message));
      setBattleView("live");
    } else update().catch((e) => setError(e.message));
  };

  const attack = attackDecks(decks);
  const blocked = !defense ? "Defina um deck de defesa antes de desafiar alguém." : !attack.length ? NO_ATTACK_DECK : "";
  const next = offer?.next_refresh ? new Date(offer.next_refresh) : null;
  const canRefresh = next && next <= new Date();
  const challenge = opponent && (
    <Challenge ctx={ctx} decks={attack} selected={deck} mode={test ? "Competitivo · Modo playtester" : "Competitivo"} opponent={opponent.name}
      opponentHeroes={opponent.heroes ?? []} opponentPros={opponent.pros}
      opponentDetails={<><Lineup cat={cat} o={opponent} /> <p className="small">
        {test ? "Partida de teste, sem gastos ou recompensas." : opponent.kind === "bot" ? "Bot do circuito. Esta partida não vale ranking."
          : "Mudar a build ou o deck pode afetar se esta partida vale ranking. O jogo usa a força do deck final."}
      </p></>}
      onCancel={() => setOpponent(null)}
      onSaved={(saved) => setDecks((list) => list.map((d) => d.id === saved.id ? saved : d))}
      onStart={(chosen) => play(chosen, opponent)} />
  );
  return (
    <div className="grid">
      {challenge}
      <div className="row page-head"><h1 style={{ margin: 0 }}>Competitivo</h1><HelpLink ctx={ctx} place="pvp" /></div>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      {!decks ? <Skeleton lines={6} /> : decks.length === 0 ? (
        <EmptyState icon="swords" text="Para jogar contra outras pessoas você precisa de um deck salvo."
          action={{ label: "Montar meu time", onClick: () => ctx.go("decks") }} />
      ) : (
        <>
          {/* U4: sem defesa, a defesa vem primeiro e ocupa a largura toda (é o passo que falta); com defesa, patente e defesa lado a lado */}
          <div className={`grid pvp-top ${defense || test ? "cols-2" : ""}`}>
            {(defense || test) && <RatingCard cat={cat} me={rank?.me} test={test} />}
            <Defense cat={cat} decks={decks} defense={defense} busy={busy === "defense"} onSet={setDef} onRemove={removeDef} test={test} />
            {!defense && !test && <RatingCard cat={cat} me={rank?.me} test={test} />}
          </div>

          <section className="panel grid" data-guide="pvp.opponents">
            <div className="row" style={{ justifyContent: "space-between" }}>
              <h3 style={{ margin: 0 }}><Glyph id="swords" size={16} /> Desafiar</h3>
              <span className="small muted">{test ? "Modo playtester: desafios de teste, nada é gasto nem creditado"
                : "Mesmo limite diário de recompensa do Modo Carreira · seus itens gastam durabilidade"}</span>
            </div>
            {blocked && (
              <p id="pvp-needs-defense" className="small" role="status" data-pvp-needs-defense style={{ margin: 0 }}>
                <Glyph id="alert" size={14} /> {!defense ? <><b>Defina sua defesa para jogar o Competitivo.</b> As cartas da defesa não lutam, então
                o deck de ataque precisa usar outras.</> : <><b>{NO_ATTACK_DECK}</b> <a href="#/decks">Abrir Decks</a></>}
              </p>
            )}
            {test && (
              <p className="small muted" style={{ margin: 0 }}>
                Sua defesa não aparece para outros jogadores e você não entra no ranking. Desafiar alguém não muda o
                ranking nem os Pontos de defesa dele. Cada desafio abre no console de eventos.
              </p>
            )}
            <div className="row">
              <select value={deck} onChange={(e) => setDeck(e.target.value)} aria-label="Deck de ataque">
                {attack.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
              </select>
              {!offer && <button type="button" disabled={!!busy || !deck} onClick={() => search(false)}>{busy === "search" ? "Procurando…" : "Procurar oponentes"}</button>}
              {offer && <button disabled={!!busy || !canRefresh} onClick={() => search(true)}>Trocar a lista</button>}
              {offer && !canRefresh && next && (
                <span className="small muted">Nova lista às {next.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}</span>
              )}
            </div>
            {offer && (
              <>
                <p className="small muted" style={{ margin: 0 }}>
                  Oponentes com índice perto do seu ({fmt(offer.index)}). Ranking só conta contra jogadores, até 3 vezes por dia
                  contra a mesma pessoa. Bots completam a lista quando falta gente.
                </p>
                <ol className="pvp-opps">
                  {offer.opponents.map((o) => (
                    <Opponent key={`${o.kind}:${o.id}`} cat={cat} o={o} myIndex={offer.index} busy={!!busy} onPlay={setOpponent} test={test} blocked={blocked} />
                  ))}
                </ol>
              </>
            )}
          </section>

          {match && match.replay?.version !== 2 && (
            <div className="panel" ref={replayRef} data-guide="pvp.result">
              <Replay key={match.id} match={match} actions={match.casual
                ? <a className="small" href={`#/pvp?partida=${match.id}`}>Abrir no console</a> : null} />
            </div>
          )}
          {match?.replay?.version === 2 && (
            <div className="panel row" data-guide="pvp.result" style={{ justifyContent: "space-between" }}>
              <span>Última batalha contra <b>{match.opponent}</b></span>
              <button type="button" onClick={() => setBattleView("result")}>Ver resultado</button>
            </div>
          )}
          {match?.replay?.version === 2 && battleView && (
            <BattleOverlay match={match} cat={cat} startAtEnd={battleView === "result"} onFinish={reveal}
              quick={!!ctx.me.perks?.includes("replay_fast")}
              onClose={() => { setBattleView(null); reveal(); }}
              actions={<button type="button" className="primary" onClick={() => { setBattleView(null); reveal(); }}>Voltar ao Competitivo</button>} />
          )}

          {/* U4: o ranking começa recolhido até a 1ª partida contra outro jogador */}
          <details className="panel grid pvp-ranking" data-guide="pvp.ranking" key={rank?.me ? "on" : "off"} open={!!rank?.me}>
            <summary><h3 style={{ margin: 0, display: "inline" }}>Ranking</h3> <span className="small muted">{rank?.me ? "" : "· abre depois da sua 1ª partida contra outro jogador (clique para ver)"}</span></summary>
            <p className="small muted" style={{ margin: "8px 0" }}>Patentes provisórias, sem temporada por enquanto: o ranking atual é a pré-temporada.</p>
            <Ranking cat={cat} data={rank} />
          </details>
        </>
      )}
    </div>
  );
}
