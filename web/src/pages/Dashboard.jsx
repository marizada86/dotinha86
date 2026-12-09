import { useEffect, useState } from "react";
import { RARITY_LABEL, api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { Skeleton } from "../ui.jsx";
import { useGuideProgress } from "../guide/Guide.jsx";
import { startIdFor } from "../guide/tasks.js";
import HomeNotices from "../Notices.jsx";
import PatchNotes from "../PatchNotes.jsx";
import PerkLock, { LockedPerkButton } from "./workshop/PerkLock.jsx";
import { QuickRepairList } from "../quick.jsx";
import { CareerArt, CircuitEmblem, FirstStepArt } from "../CareerArt.jsx";
import "../home.css";
import Pve from "./Pve.jsx";
import { nextStageOf } from "../careerRegion.js";
import { savedDeck } from "../deckPower.jsx";
import MissionPanel from "../MissionPanel.jsx";
import { TodayList } from "../Today.jsx";

import { NO_ATTACK_DECK, attackDecks } from "../defense.js";
// Início (PLAN-DOTA86-074 §2.3), de cima para baixo: um só próximo passo; Agora (a lista do botão do topo); Sua trilha;
// uma linha de decks; Novidades recolhidas. Moedas ficam só no topo; as partidas, no Histórico.
function NextChallenge({ circuits, power, go, wear, onChallenge, invite }) {
  if (!circuits) return <Skeleton lines={3} />;
  const next = nextStageOf(circuits);
  if (!next) {
    return (
      <div className="panel home-next done">
        <Glyph id="throne" size={32} />
        <div>
          <h2>Modo Carreira completo</h2>
          <p className="muted">Você venceu as {circuits.total} etapas. Repetir etapas rende a recompensa normal, com o limite diário.</p>
        </div>
        <button className="primary career-action career-action--play" onClick={() => go("pve")}>Jogar de novo</button>
        {invite}
      </div>
    );
  }
  const circuit = circuits.circuits.find((c) => c.stages.includes(next));
  const prize = next.first_clear ?? circuit.first_clear;
  return (
    <section className="panel home-next home-next-campaign" data-guide="inicio.next" aria-labelledby="home-next-title">
      <CareerArt />
      <div className="home-next-info">
        <div className="circuit-heading">
          <CircuitEmblem circuitId={circuit.phase ?? circuit.id} />
          <span className="small muted">Próximo desafio · {next.circuit_name} {next.index}/{next.of}</span>
        </div>
        <h2 id="home-next-title">{next.circuit_name} {next.index}/{next.of}{next.final ? " · final" : ""}</h2>
        <p>
          contra <b>{next.team ?? "um time sem carta"}</b>{" "}
          <span className="muted">({next.heroes.join(", ")}) · até {RARITY_LABEL[next.rarity]} · nível {next.level}</span>
        </p>
        <p className="small muted">
          {prize.points > 0 || prize.fragments > 0
            ? `1ª vitória: +${prize.points} Pontos e +${prize.fragments} Fragmentos`
            : "Prêmio desta etapa já recebido em outra região"}
          {next.final && circuit.circuit_clear.chests > 0 ? ` · fechar o circuito: ${circuit.circuit_clear.chests} baú(s)` : ""}
        </p>
        {invite}
      </div>
      <div className="home-next-vs">
        <span><span className="small muted">Você</span><b className="ok">{power ? Math.round(power).toLocaleString("pt-BR") : "—"}</b></span>
        <Glyph id="swords" size={22} />
        <span><span className="small muted">Bot</span><b className="bad">{Math.round(next.power).toLocaleString("pt-BR")}</b></span>
      </div>
      <button className="primary career-action career-action--play home-next-go" data-guide="inicio.challenge"
        onClick={() => onChallenge(next)}><Glyph id="swords" size={16} /> {next.training_deck && !power ? "Jogar Pro Net" : "Desafiar"}</button>
      {wear && (
        <div className="home-next-wear" role="status">
          <span className="bad"><Glyph id="gear-broken" size={14} /> {wear.count} {wear.count === 1 ? "item do deck está desgastado" : "itens do deck estão desgastados"}</span>
          <span className="row">
            <LockedPerkButton ctx={wear.ctx} perk="repair_all">
              <button type="button" className="small" disabled={!wear.owned || wear.cost > wear.fragments} onClick={wear.onRepair}>Reparar tudo · {wear.cost} Fragmentos</button>
            </LockedPerkButton>
            <a className="small" href="#/combate?reparo">Outras formas de reparar</a>
          </span>
          {!wear.owned && <PerkLock names={["Bancada de reparo"]} />}
          <QuickRepairList ctx={wear.ctx} ids={wear.ids} onDone={wear.reload} />
        </div>
      )}
    </section>
  );
}

/** Passo antes do desafio: um texto e um botão. */
function Step({ icon, art, title, text, label, onClick, guide, invite }) {
  return (
    <div className="panel home-next done home-step">
      {art ? <FirstStepArt piece={art} /> : <Glyph id={icon} size={32} />}
      <div>
        <span className="small muted">Próximo passo</span>
        <h2>{title}</h2>
        <p className="muted">{text}</p>
        {invite}
      </div>
      <button type="button" className="primary home-next-go" data-guide={guide} onClick={onClick}>{label}</button>
    </div>
  );
}

// Convite do guia no 1º acesso (PLAN-DOTA86-010 §1.1), agora um link dentro do próximo passo.
function GuideInvite({ ctx }) {
  const { progress, post } = useGuideProgress();
  if (!progress?.invite || !progress.next) return null;
  return (
    <p className="small home-invite" data-guide="inicio.invite">
      Primeira vez no Dotinha86?{" "}
      <button type="button" className="ghost small" onClick={() => { ctx.guide.start(startIdFor(progress.next, progress)); post({ dismiss: "invite" }); }}>
        Mostrar o caminho
      </button>
    </p>
  );
}

export default function Dashboard({ ctx }) {
  const { me, go, refresh, notify } = ctx;
  const [decks, setDecks] = useState(null);
  const [previews, setPreviews] = useState({});
  const [circuits, setCircuits] = useState(null);
  const [challenge, setChallenge] = useState(null);
  const [error, setError] = useState("");
  const [news, setNews] = useState({ notices: 0, patch: false });

  const load = async () => {
    const [ds, cs] = await Promise.all([api("decks"), api("pve/circuits")]);
    setDecks(ds);
    setCircuits(cs);
    const pvs = await Promise.all(ds.map((d) => api(`decks/${d.id}/preview`).catch(() => null)));
    setPreviews(Object.fromEntries(ds.map((d, i) => [d.id, pvs[i]])));
  };
  useEffect(() => { load().catch((e) => setError(e.message)); }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const autoRepair = async (deck) => {
    try {
      const cost = previews[deck.id].reparo.cost;
      const ok = await ctx.confirm({
        sure: "reparos", title: "Reparar o deck", confirmLabel: `Reparar por ${cost} Fragmentos`,
        body: <p>Todos os itens do deck <b>{deck.name}</b> voltam à durabilidade máxima por <b>{cost} Fragmentos</b>.</p>,
      });
      if (!ok) return;
      await api(`decks/${deck.id}/auto-repair`, { expected_cost: cost });
      notify("Deck reparado");
      await refresh();
      await load();
    } catch (e) { setError(e.message); }
  };

  const preferredId = savedDeck();
  const attack = attackDecks(decks);                            // o deck da defesa não é opção de ataque (PLAN-DOTA86-067)
  const selectedDeck = attack.find((deck) => String(deck.id) === preferredId) ?? attack.slice()
    .sort((a, b) => (previews[b.id]?.potenciais.poder_efetivo ?? 0) - (previews[a.id]?.potenciais.poder_efetivo ?? 0))[0];
  const power = previews[selectedDeck?.id]?.potenciais.poder_efetivo;
  const repair = previews[selectedDeck?.id]?.reparo;
  const wear = repair?.cost > 0 ? { count: repair.cards.length, cost: repair.cost, fragments: me.fragments, onRepair: () => autoRepair(selectedDeck), ctx, ids: repair.cards, reload: load, owned: !!me.perks?.includes("repair_all") } : null;
  const worn = (decks ?? []).filter((d) => previews[d.id]?.reparo.cost > 0).length;
  const next = circuits && nextStageOf(circuits);
  const invite = <GuideInvite ctx={ctx} />;

  // Um passo só, na ordem do plano: pacote inicial, montar o time, escolher a região, desafiar.
  const step = () => {
    if (me.starter?.left > 0) {
      return <Step icon="chest" art="bau-pacote-inicial-r2" title="Abrir o pacote inicial" invite={invite} label="Abrir o pacote inicial" guide="inicio.starter"
        text={`${me.starter.left} ${me.starter.left === 1 ? "baú grátis" : "baús grátis"} com as cartas do seu primeiro time.`}
        onClick={() => go("loja")} />;
    }
    if (!decks || !circuits) return <Skeleton lines={3} />;
    if (me.locks?.pve || decks.length === 0) {
      return <Step icon="swords" art="cartas-primeiro-deck-r2" title="Montar o time" invite={invite} label="Montar meu time" guide="inicio.first-deck"
        text="Um pro-player e um herói em cada uma das cinco posições. Salvar o deck abre o Modo Carreira."
        onClick={() => go("decks")} />;
    }
    if (!circuits.region) {
      return <Step icon="swords" title="Escolher a região" invite={invite} label="Escolher a região" onClick={() => go("pve")}
        text="Sua Carreira começa por uma região. Escolha onde jogar o Pro Net; dá para trocar depois." />;
    }
    if (!attack.length && !next?.training_deck) {
      return <Step icon="swords" title="Montar um deck de ataque" label="Abrir Decks" text={NO_ATTACK_DECK} onClick={() => go("decks")} />;
    }
    return <NextChallenge circuits={circuits} power={power} go={go} wear={wear} invite={invite}
      onChallenge={(target) => setChallenge({ target, circuits, decks: attack, deckId: selectedDeck?.id })} />;
  };
  const circuit = next && circuits.circuits.find((c) => c.stages.includes(next));

  return (
    <div className="grid home">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h1 style={{ margin: 0 }}>{me.username ? `Olá, ${me.username}` : "Olá"}</h1>
        <button type="button" className="ghost small" data-keeps-panel onClick={ctx.openGuide}>Abrir o Guia</button>
      </div>
      {error && <div className="error">{error}</div>}
      {step()}
      {challenge && (
        <Pve ctx={ctx} home={challenge} onHomeClose={() => {
          setChallenge(null);
          load().catch((failure) => setError(failure.message));
          requestAnimationFrame(() => document.querySelector('[data-guide="inicio.challenge"]')?.focus({ preventScroll: true }));
        }} />
      )}

      <div className="home-cols">
        <section className="panel" data-guide="inicio.tasks" aria-labelledby="home-today">
          <h3 id="home-today">Agora</h3>
          <TodayList rows={ctx.todayRows} />
        </section>
        <section className="panel grid home-trail" aria-labelledby="home-trail">
          <h3 id="home-trail">Sua trilha</h3>
          <p className="home-career">
            <span>
              {circuit ? <>Carreira: <b>{next.circuit_name} {next.index}/{next.of}</b> · </> : "Carreira: "}
              {me.pve.total > 0 ? `${me.pve.cleared}/${me.pve.total} etapas vencidas` : "região ainda não escolhida"}
            </span>
            <a href="#/pve">Ver a trilha</a>
          </p>
          <MissionPanel ctx={ctx} />
        </section>
      </div>

      <div className="home-foot">
      {decks?.length > 0 && (
        <p className="panel home-line">
          <span>
            <b>Seus decks:</b> {decks.length}
            {worn > 0 && <span className="bad"> · {worn} com itens desgastados</span>}
          </span>
          <a href="#/decks">Abrir Decks</a>
        </p>
      )}

      <details className="panel home-news">
        <summary>
          <b>Novidades</b>
          {news.notices > 0 && <span className="tag warn">{news.notices === 1 ? "1 aviso novo" : `${news.notices} avisos novos`}</span>}
          {news.patch && <span className="tag warn">patch novo</span>}
          <span className="small muted">avisos e o último patch</span>
        </summary>
        <div className="grid">
          <HomeNotices ctx={ctx} onUnread={(n) => setNews((v) => ({ ...v, notices: n }))} />
          <PatchNotes onUnread={(patch) => setNews((v) => ({ ...v, patch }))} />
        </div>
      </details>
      </div>
    </div>
  );
}
