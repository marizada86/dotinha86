import { useEffect, useRef, useState } from "react";
import Replay from "../Replay.jsx";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { TitleTag } from "../Title.jsx";
import { EmptyState, Skeleton } from "../ui.jsx";
import "../play.css";

// Arena PvP (SPEC-DOTA86-008 M2.3). Bíblia §1.1: você à esquerda em verde, adversário à direita em vermelho;
// nenhum estado só por cor (ícone e texto junto, U2). O índice de força vai de 0 a 20 (vitórias contra os 20 bots).
const fmt = (x, d = 1) => Number(x).toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });
const pct = (x) => `${Math.round(x * 100)}%`;
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;

function Lineup({ cat, o }) {
  const team = o.team ? cat.team[o.team]?.name ?? o.team : "Sem carta de time";
  return (
    <>
      <span className="small">{team} · {cat.tactics[o.tactic] ?? o.tactic}</span>
      <span className="small muted pve-heroes">{o.heroes.map((h) => cat.hero[h]?.name ?? h).join(" · ")}</span>
    </>
  );
}

function RatingCard({ me }) {
  if (!me) {
    return (
      <section className="panel pvp-rating" data-guide="pvp.rating">
        <h3 style={{ margin: 0 }}>Sem patente ainda</h3>
        <p className="small muted" style={{ margin: 0 }}>Sua patente aparece depois da primeira partida contra outro jogador. Todo mundo começa com 1.000.</p>
      </section>
    );
  }
  return (
    <section className="panel pvp-rating" data-guide="pvp.rating">
      <span className="small muted">Sua patente</span>
      <b className="pvp-rank"><Glyph id="crown-plus" size={18} /> {me.rank}</b>
      <span className="pvp-num">{fmt(me.rating, 0)}</span>
      <span className="small">{me.pos}º no ranking · {plural(me.wins, "vitória", "vitórias")} e {plural(me.losses, "derrota", "derrotas")} no ataque</span>
      <span className="small muted">Defesa: {plural(me.defense_wins, "vencida", "vencidas")} · {plural(me.defense_losses, "perdida", "perdidas")}</span>
    </section>
  );
}

function Defense({ cat, decks, defense, busy, onSet }) {
  const [deck, setDeck] = useState("");
  useEffect(() => { setDeck(String(defense?.deck ?? decks[0]?.id ?? "")); }, [defense, decks]);
  return (
    <section className="panel grid" data-guide="pvp.defense">
      <h3 style={{ margin: 0 }}><Glyph id="shield-ok" size={16} /> Sua defesa</h3>
      <p className="small muted" style={{ margin: 0 }}>
        Outros jogadores desafiam este deck quando você não está jogando. Ele fica congelado como está agora: mudar a
        coleção depois não muda a defesa, e a defesa não gasta durabilidade.
      </p>
      {defense ? (
        <div className="pvp-def">
          <span className="pvp-num">{fmt(defense.index)}</span>
          <div className="grid" style={{ gap: 2 }}>
            <span className="small muted">índice de força</span>
            <Lineup cat={cat} o={defense} />
          </div>
        </div>
      ) : <p className="small" style={{ margin: 0 }}><b>Você ainda não tem defesa.</b> Sem ela, ninguém pode desafiar você.</p>}
      <div className="row">
        <select value={deck} onChange={(e) => setDeck(e.target.value)} aria-label="Deck de defesa">
          {decks.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
        </select>
        <button className={defense ? "" : "primary"} disabled={busy || !deck} onClick={() => onSet(Number(deck))}>
          {busy ? "Calculando…" : defense ? "Trocar a defesa" : "Definir como defesa"}
        </button>
      </div>
    </section>
  );
}

function Opponent({ cat, o, myIndex, busy, onPlay }) {
  const share = 100 * o.expected;
  return (
    <li className="panel pvp-opp">
      <div className="pvp-opp-head">
        <b className="pvp-opp-name">{o.kind === "bot" ? <Glyph id="gear-broken" size={14} /> : <Glyph id="swords" size={14} />} {o.name} <TitleTag title={o.title} small /></b>
        <span className={`tag ${o.ranked ? "" : "muted"}`}>{o.kind === "bot" ? "bot do circuito · sem ranking" : "jogador · vale ranking"}</span>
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
      <button className="primary" disabled={busy} onClick={() => onPlay(o)}><Glyph id="swords" size={16} /> Desafiar</button>
    </li>
  );
}

function Ranking({ data }) {
  if (!data) return <Skeleton lines={5} />;
  if (!data.top.length) return <p className="small muted">Ninguém no ranking ainda. A primeira vitória contra outro jogador abre a tabela.</p>;
  return (
    <table className="pvp-table">
      <caption className="sr-only">Ranking do PvP: posição, jogador, patente, pontos e vitórias</caption>
      <thead><tr><th scope="col">#</th><th scope="col">Jogador</th><th scope="col">Patente</th><th scope="col">Pontos</th><th scope="col">V–D</th></tr></thead>
      <tbody>
        {data.top.map((r) => (
          <tr key={r.pos} className={r.me ? "me" : ""} aria-current={r.me ? "true" : undefined}>
            <td>{r.pos}</td><td>{r.name} <TitleTag title={r.title} small />{r.me && <span className="tag">você</span>}</td><td>{r.rank}</td>
            <td className="num">{fmt(r.rating, 0)}</td><td className="num">{r.wins}–{r.losses}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

// Arena trancada (PLAN-DOTA86-013 D6–D7): mostra a conquista "Pronto para a Arena" com o progresso.
function ArenaLock({ ctx }) {
  const [arena, setArena] = useState(null);
  const [rank, setRank] = useState(null);
  useEffect(() => {
    api("achievements").then((st) => setArena(st.categories.flatMap((c) => c.items).find((a) => a.id === "pronto-arena")));
    api("pvp/ranking").then(setRank, () => {});
  }, []);
  const pg = arena?.progress;
  return (
    <div className="grid">
      <h1>Arena PvP</h1>
      <section className="panel arena-lock" data-guide="pvp.lock">
        <h3 style={{ margin: 0 }}><Glyph id="alert" size={16} /> Arena trancada</h3>
        <p style={{ margin: 0 }}>
          A Arena abre com a conquista <b>Pronto para a Arena</b>: {arena ? arena.condition.replace(" Destrava a Arena PvP.", "") : "…"}
        </p>
        {pg && (
          <>
            <div className="ach-bar" role="progressbar" aria-valuemin={0} aria-valuemax={pg.target} aria-valuenow={pg.value}
              aria-label="Progresso para abrir a Arena"><span style={{ width: `${(100 * pg.value) / pg.target}%` }} /></div>
            <span className="small muted">
              {ctx.me.pve.cleared >= 5 ? "Circuito Amador vencido" : `Circuito Amador: ${Math.min(ctx.me.pve.cleared, 5)}/5 etapas`}
              {" · "}{pg.value > Math.min(ctx.me.pve.cleared, 5) ? "deck completo salvo" : "falta salvar um deck completo"}
            </span>
          </>
        )}
        <div className="row">
          <button type="button" className="primary" onClick={() => ctx.go("guia")}>Ver o caminho no Guia</button>
          <button type="button" onClick={() => ctx.go("conquistas")}>Conquistas</button>
        </div>
      </section>
      <section className="panel grid" data-guide="pvp.ranking">
        <h3 style={{ margin: 0 }}>Ranking</h3>
        <Ranking data={rank} />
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
  const [rank, setRank] = useState(null);
  const [match, setMatch] = useState(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const replayRef = useRef(null);

  const loadRank = () => api("pvp/ranking").then(setRank);
  useEffect(() => {
    (async () => {
      const [ds, def] = await Promise.all([api("decks"), api("pvp/defense"), loadRank()]);
      setDecks(ds);
      setDefense(def.defense);
      if (ds[0]) setDeck(String(ds[0].id));
      const o = await api("pvp/opponents");             // {opponents: null} enquanto não há lista
      if (o.opponents) setOffer(o);
    })().catch((e) => setError(e.message));
  }, []);
  useEffect(() => { if (match) replayRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }, [match]);

  const run = async (label, fn) => {
    setBusy(label);
    setError("");
    try { await fn(); } catch (e) { setError(e.message); }
    setBusy("");
  };
  const setDef = (id) => run("defense", async () => {
    setDefense(await api("pvp/defense", { deck: id }, "PUT"));
    ctx.notify("Defesa congelada");
  });
  const search = (refreshList) => run("search", async () => {
    setOffer(await api(`pvp/opponents?deck=${deck}${refreshList ? "&refresh=1" : ""}`));
  });
  const play = (o) => run("battle", async () => {
    setMatch(await api("pvp/battle", { deck: Number(deck), opponent: { kind: o.kind, id: o.id } }));
    await Promise.all([refresh(), loadRank()]);
  });

  const next = offer?.next_refresh ? new Date(offer.next_refresh) : null;
  const canRefresh = next && next <= new Date();
  return (
    <div className="grid">
      <h1>Arena PvP</h1>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      {!decks ? <Skeleton lines={6} /> : decks.length === 0 ? (
        <EmptyState icon="swords" text="Para jogar contra outras pessoas você precisa de um deck salvo."
          action={{ label: "Montar meu time", onClick: () => ctx.go("decks") }} />
      ) : (
        <>
          <div className="grid cols-2">
            <RatingCard me={rank?.me} />
            <Defense cat={cat} decks={decks} defense={defense} busy={busy === "defense"} onSet={setDef} />
          </div>

          <section className="panel grid" data-guide="pvp.opponents">
            <div className="row" style={{ justifyContent: "space-between" }}>
              <h3 style={{ margin: 0 }}><Glyph id="swords" size={16} /> Desafiar</h3>
              <span className="small muted">Mesmo limite diário de recompensa do PvE · seus itens gastam durabilidade</span>
            </div>
            <div className="row">
              <select value={deck} onChange={(e) => setDeck(e.target.value)} aria-label="Deck de ataque">
                {decks.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
              </select>
              {!offer && <button className="primary" disabled={!!busy} onClick={() => search(false)}>{busy === "search" ? "Procurando…" : "Procurar oponentes"}</button>}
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
                    <Opponent key={`${o.kind}:${o.id}`} cat={cat} o={o} myIndex={offer.index} busy={!!busy} onPlay={play} />
                  ))}
                </ol>
              </>
            )}
          </section>

          {match && (
            <div className="panel" ref={replayRef} data-guide="pvp.result">
              <Replay key={match.id} match={match} />
            </div>
          )}

          <section className="panel grid" data-guide="pvp.ranking">
            <h3 style={{ margin: 0 }}>Ranking</h3>
            <p className="small muted" style={{ margin: 0 }}>Patentes provisórias, sem temporada por enquanto: o ranking atual é a pré-temporada.</p>
            <Ranking data={rank} />
          </section>
        </>
      )}
    </div>
  );
}
