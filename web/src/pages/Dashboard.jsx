import { useEffect, useState } from "react";
import { RARITY_LABEL, api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { DayCounter, EmptyState, Skeleton } from "../ui.jsx";
import { useGuideProgress } from "../guide/Guide.jsx";
import { chapterOf, startIdFor, taskById } from "../guide/tasks.js";
import { MatchChip } from "./Matches.jsx";
import HomeNotices from "../Notices.jsx";
import PatchNotes from "../PatchNotes.jsx";
import PerkLock, { LockedPerkButton } from "./workshop/PerkLock.jsx";
import Pending from "../Pending.jsx";
import { QuickRepairList } from "../quick.jsx";
import "../home.css";
import Pve from "./Pve.jsx";
import { nextStageOf } from "../careerRegion.js";
import { savedDeck } from "../deckPower.jsx";
import MissionPanel from "../MissionPanel.jsx";
import SponsorshipPanel from "../SponsorshipPanel.jsx";

import { NO_ATTACK_DECK, attackDecks } from "../defense.js";
// Início (PLAN-DOTA86-008 §2.2): o que fazer agora. Próximo desafio, tarefas do dia, últimas partidas e decks.
// Moedas ficam só no topo.
function NextChallenge({ circuits, power, go, wear, onChallenge }) {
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
        <button className="primary" onClick={() => go("pve")}>Jogar de novo</button>
      </div>
    );
  }
  const circuit = circuits.circuits.find((c) => c.stages.includes(next));
  const prize = next.first_clear ?? circuit.first_clear;
  return (
    <div className="panel home-next" data-guide="inicio.next">
      <div className="home-next-info">
          <span className="small muted">Próximo desafio · {next.circuit_name} {next.index}/{next.of}</span>
        <h2>{next.circuit_name} {next.index}/{next.of}{next.final ? " · final" : ""}</h2>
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
      </div>
      <div className="home-next-vs">
        <span><span className="small muted">Você</span><b className="ok">{power ? Math.round(power).toLocaleString("pt-BR") : "—"}</b></span>
        <Glyph id="swords" size={22} />
        <span><span className="small muted">Bot</span><b className="bad">{Math.round(next.power).toLocaleString("pt-BR")}</b></span>
      </div>
      <button className="primary home-next-go" data-guide="inicio.challenge"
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
    </div>
  );
}

export default function Dashboard({ ctx }) {
  const { me, go, refresh, notify } = ctx;
  const [decks, setDecks] = useState(null);
  const [previews, setPreviews] = useState({});
  const [matches, setMatches] = useState(null);
  const [circuits, setCircuits] = useState(null);
  const [challenge, setChallenge] = useState(null);
  const [error, setError] = useState("");

  const load = async () => {
    const [ds, ms, cs] = await Promise.all([api("decks"), api("matches"), api("pve/circuits")]);
    setDecks(ds);
    setMatches(ms.filter((m) => !m.casual));    // partida de teste não entra no Início nem na contagem (PLAN-011 §1)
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

  const t = me.today;
  const preferredId = savedDeck();
  const attack = attackDecks(decks);                            // o deck da defesa não é opção de ataque (PLAN-DOTA86-067)
  const selectedDeck = attack.find((deck) => String(deck.id) === preferredId) ?? attack.slice()
    .sort((a, b) => (previews[b.id]?.potenciais.poder_efetivo ?? 0) - (previews[a.id]?.potenciais.poder_efetivo ?? 0))[0];
  const power = previews[selectedDeck?.id]?.potenciais.poder_efetivo;
  const repair = previews[selectedDeck?.id]?.reparo;
  const wear = repair?.cost > 0 ? { count: repair.cards.length, cost: repair.cost, fragments: me.fragments, onRepair: () => autoRepair(selectedDeck), ctx, ids: repair.cards, reload: load, owned: !!me.perks?.includes("repair_all") } : null;
  const wins = (matches ?? []).filter((m) => m.won).length;
  const plusHint = (key) => (me.vip ? undefined : `Com Dotinha+: ${me.vip_offer.limits[key]} por dia`);
  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h1 style={{ margin: 0 }}>{me.username ? `Olá, ${me.username}` : "Olá"}</h1>
        <button type="button" className="ghost small" data-keeps-panel onClick={ctx.openGuide}>Abrir o Guia</button>
      </div>
      {error && <div className="error">{error}</div>}
      <HomeNotices ctx={ctx} />
      <PatchNotes />
      {me.requests?.unseen > 0 && (
        <div className="panel row" role="status" style={{ justifyContent: "space-between" }}>
          <span><Glyph id="alert" size={16} /> O dono respondeu {me.requests.unseen === 1 ? "um pedido seu" : `${me.requests.unseen} pedidos seus`} de personagem.</span>
          <button type="button" className="primary" onClick={() => go("pedidos")}>Ver respostas</button>
        </div>
      )}

      {circuits && !circuits.region ? (
        <>
          <EmptyState icon="swords" text="Sua Carreira começa por uma região. Escolha onde jogar o Pro Net; dá para trocar depois."
            action={{ label: "Escolher a região", onClick: () => go("pve") }} />
          {me.starter?.left > 0 && <a className="small" href="#/loja" data-guide="inicio.starter">Abrir o pacote inicial</a>}
        </>
      ) : circuits?.circuits[0]?.stages.some((stage) => stage.status === "next" && stage.training_deck) && decks ? (
        <>
          <NextChallenge circuits={circuits} power={power} go={go} wear={wear}
            onChallenge={(target) => setChallenge({ target, circuits, decks: attack, deckId: selectedDeck?.id })} />
          {me.starter?.left > 0 && <a className="small" href="#/loja" data-guide="inicio.starter">Abrir o pacote inicial</a>}
        </>
      ) : me.starter?.left > 0 ? (
        <EmptyState icon="chest" text={`Missão 1: primeiro combate. Comece pelo seu pacote inicial: ${me.starter.left} ${me.starter.left === 1 ? "baú grátis" : "baús grátis"} com as cartas do seu primeiro time.`}
          action={{ label: "Abrir o pacote inicial", onClick: () => go("loja"), guide: "inicio.starter" }} />
      ) : decks && decks.length > 0 && !attack.length ? (
        <EmptyState icon="swords" text={NO_ATTACK_DECK} action={{ label: "Abrir Decks", onClick: () => go("decks") }} />
      ) : decks && decks.length === 0 ? (
        <EmptyState icon="swords" text="Você ainda não tem deck. Monte o primeiro time com as cartas dos baús iniciais."
          action={{ label: "Montar meu primeiro time", onClick: () => go("decks"), guide: "inicio.first-deck" }} />
      ) : (
        <NextChallenge circuits={circuits} power={power} go={go} wear={wear}
          onChallenge={(target) => setChallenge({ target, circuits, decks: attack, deckId: selectedDeck?.id })} />
      )}
      {challenge && (
        <Pve ctx={ctx} home={challenge} onHomeClose={() => {
          setChallenge(null);
          load().catch((failure) => setError(failure.message));
          requestAnimationFrame(() => document.querySelector('[data-guide="inicio.challenge"]')?.focus({ preventScroll: true }));
        }} />
      )}
      <GuideNext ctx={ctx} />
      <Pending ctx={ctx} />
      <MissionPanel ctx={ctx} />
      <SponsorshipPanel ctx={ctx} compact />

      <div className="grid cols-2">
        <div className="panel">
          <h3>Cotas do dia</h3>
          <div className="home-tasks" data-guide="inicio.tasks">
            <DayCounter label="Baú grátis" value={t.free_chests_claimed} cap={t.free_chests_cap} doneText="aberto"
              hint={plusHint("free_chests")} onClick={() => go("loja")} />
            <DayCounter label="Forja" value={t.forges} cap={t.forges_cap} doneText="feita"
              hint={plusHint("forges")} onClick={() => go("combate")} />
            <DayCounter label="Partidas com recompensa cheia" value={t.full_reward_matches} cap={t.full_reward_cap} doneText="esgotadas"
              hint={`Depois do limite, a recompensa cai para ${Math.round(me.prices.after_cap_mult * 100)}%.${me.vip ? "" : ` ${plusHint("full_reward_matches")}.`}`}
              onClick={() => go("pve")} />
            <DayCounter label="Baús comprados" value={t.chests_bought} cap={t.chests_cap} hint={plusHint("chests")} onClick={() => go("loja")} />
            <DayCounter label="Pacotes avulsos" value={t.singles_bought} cap={t.singles_cap} hint={`Renovam de 8 em 8 horas.${me.vip ? "" : ` Com Dotinha+: ${me.vip_offer.limits.singles} a cada 8 h`}`} onClick={() => go("loja")} />
          </div>
          <p className="small muted">Modo Carreira: {me.pve.cleared}/{me.pve.total} etapas vencidas.</p>
        </div>

        <div className="panel">
          <div className="row" style={{ justifyContent: "space-between" }}>
            <h3 style={{ margin: 0 }}>Últimas partidas</h3>
            {matches?.length > 0 && <a className="small" href="#/pve?aba=historico">{wins} vitórias em {matches.length} · ver todas</a>}
          </div>
          {!matches ? <Skeleton lines={3} /> : matches.length === 0 ? <p className="muted">Nenhuma ainda.</p> : (
            <div className="mlist">{matches.slice(0, 4).map((m) => <MatchChip key={m.id} m={m} compact />)}</div>
          )}
        </div>
      </div>

      {decks?.length > 0 && (
        <div className="panel">
          <h3>Seus decks</h3>
          <div className="home-decks">
            {decks.map((d) => {
              const pv = previews[d.id];
              const cost = pv?.reparo.cost ?? 0;
              return (
                <div key={d.id} className="home-deck">
                  <b className="home-deck-name">{d.name}</b>
                  <span className="small muted">{ctx.cat.tactics[d.tactic] ?? d.tactic}</span>
                  <span className="home-deck-pw">{pv ? Math.round(pv.potenciais.poder_efetivo).toLocaleString("pt-BR") : "—"}<span className="small muted"> poder</span></span>
                  <span className={`small ${cost ? "bad" : "muted"}`}>
                    {!pv ? "…" : cost ? <><Glyph id="gear-broken" size={14} /> {pv.reparo.cards.length} itens desgastados · {cost} Fragmentos</> : "itens em dia"}
                  </span>
                  <div className="row">
                    {cost > 0 && <button className="small" onClick={() => autoRepair(d)} disabled={!me.perks?.includes("repair_all") || me.fragments < cost}
                      title={me.perks?.includes("repair_all") ? undefined : "Pede a Melhoria Bancada de reparo"}>Reparar tudo</button>}
                    <button className="small" onClick={() => go(`decks?${d.id}`)}>Editar</button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

// Convite no 1º acesso e "Próximo passo do guia" (PLAN-DOTA86-010 §1.1, Q1–Q2; SPEC-DOTA86-011 G2).
// Fica enquanto os capítulos 1 e 2 (colecionável e Missão 1) não acabam; nada é forçado.
function GuideNext({ ctx }) {
  const { progress, post } = useGuideProgress();
  if (!progress || !progress.next) return null;
  const task = taskById(progress.next);
  const chapter = chapterOf(progress.next);
  if (!task || chapter?.id === "rotina") return null;
  const show = () => { ctx.guide.start(startIdFor(task.id, progress)); if (progress.invite) post({ dismiss: "invite" }); };
  const tip = task.id === "fill-deck" ? progress.deck?.tips?.[0] : null;
  if (progress.invite) {
    return (
      <section className="panel guide-next" data-guide="inicio.invite" aria-labelledby="guide-invite-title">
        <h3 id="guide-invite-title" style={{ margin: 0 }}>Primeira vez no Dotinha86?</h3>
        <p style={{ margin: 0 }}>O guia mostra o caminho: abrir os 5 baús do pacote, montar seu deck com as dicas do colecionador e vencer o primeiro combate.</p>
        <div className="row">
          <button type="button" className="primary" onClick={show}>Mostrar</button>
          <button type="button" className="ghost" onClick={() => post({ dismiss: "invite" })}>Agora não</button>
        </div>
      </section>
    );
  }
  if (progress.dismissed.includes("next-card")) return null;
  const route = task.steps.find((s) => s.advance?.route)?.advance.route;
  return (
    <section className="panel guide-next" data-guide="inicio.guide-next">
      <span className="small muted">Próximo passo do guia · {chapter.title}</span>
      <h3 style={{ margin: 0 }}>{task.title}</h3>
      <p className="small" style={{ margin: 0 }}>{tip ? `Faltam ${progress.deck.gaps.length}. Dica: ${tip.text}` : task.why}</p>
      <div className="row">
        <button type="button" className="primary" onClick={show}>Mostrar como</button>
        {route && <button type="button" onClick={() => ctx.go(route)}>Ir sozinho</button>}
        <span className="spacer" />
        <button type="button" className="ghost small" onClick={() => post({ dismiss: "next-card" })}>Esconder</button>
      </div>
    </section>
  );
}
