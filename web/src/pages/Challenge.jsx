import { tint } from "../tint.jsx";
import { useEffect, useMemo, useRef, useState } from "react";
import { api, RARITY_LABEL } from "../api.js";
import DeckBuild, { BuildThumbnail, rarityFrame } from "../DeckBuild.jsx";
import { droppedText, pruneSales } from "../sales.js";
import { cardStats, fmtPct } from "../cardStats.js";
import { counterEdge, counterMarks, counterRows } from "../counters.js";
import { Glyph, PosGlyph } from "../Icons.jsx";
import MiniCard from "../MiniCard.jsx";
import { candidates, clearItems, itemIds, normalizeDeck, placeCard, POS_NAME, tacticText } from "../deck.js";
import { defenseWarning } from "../defense.js";
import { GUIDE_CHANGED } from "../guide/Guide.jsx";
import { OWN, ownSet } from "../ownArt.js";
import { relativeLevel } from "../powerLevel.js";
import ShopDialog from "../ShopDialog.jsx";
import Tip from "../Tip.jsx";
import { CardPicker, Skeleton } from "../ui.jsx";
import ChallengeModal from "./ChallengeModal.jsx";

const format = (number) => Math.round(number).toLocaleString("pt-BR");
const POWER_HELP = "Power Deck soma a força das cinco posições nas três fases, com cartas, itens, níveis e tática. Serve para comparar times; não é chance de vitória.";

// Os dois times lado a lado em miniaturas, uma linha por posição (PLAN-DOTA86-074, 2º ajuste do playtest): o seu à esquerda
// e o adversário espelhado, herói contra herói. Do seu lado, tocar no pro ou no herói mostra os outros para trocar; tocar no
// inventário abre as lojas daquele herói.
function Matchup({ cat, mine, theirs, marks, onPro, onHero, onBag }) {
  const size = cat.rules.max_items ?? 6;
  const signs = (pro, hero) => Boolean(pro && hero && cat.pro[pro.card_id]?.signature_pool?.includes(hero.card_id));
  const empty = (label, action) => <button type="button" className="slot-empty mini-empty" onClick={action}>{label}</button>;
  return (
    <ol className="vs-rows">
      {[1, 2, 3, 4, 5].map((position) => {
        const me = mine?.[position - 1];
        const foe = theirs[position - 1];
        const name = me?.hero ? cat.hero[me.hero.card_id]?.name ?? me.hero.card_id : "Sem herói";
        const bag = me?.items.slice(0, size) ?? [];
        return (
          <li className="vs-row" key={position}>
            <span className="vs-pos"><PosGlyph pos={position} size={14} /> Pos {position} · {POS_NAME[position]}</span>
            <div className="vs-side vs-mine" role="group" aria-label={`Seu time, posição ${position}`}>
              <EdgeMark mark={marks?.mine[position]} />
              {me && <>
                {me.pro ? <MiniCard cat={cat} card={me.pro} signature={signs(me.pro, me.hero)} onClick={() => onPro(position, me.pro)} />
                  : empty("+ Pro-player", () => onPro(position))}
                {me.hero ? <MiniCard cat={cat} card={me.hero} onClick={() => onHero(position, me.hero)} />
                  : empty("+ Herói", () => onHero(position))}
                <button type="button" className="challenge-bag" data-bag={position}
                  aria-label={`Inventário e lojas de ${name}`} onClick={() => onBag(position)}>
                  <span className="sr-only">{bag.length ? bag.map((card) => cat.item[card.card_id]?.name).join(", ") : "Sem itens"}</span>
                  {Array.from({ length: size }, (_, i) => (bag[i]
                    ? <BuildThumbnail key={i} cat={cat} card={bag[i]} width={34} height={26} />
                    : <i key={i} aria-hidden="true" />))}
                </button>
              </>}
            </div>
            <div className="vs-side vs-theirs" role="group" aria-label={`Adversário, posição ${position}`}>
              {foe && <>
                <EdgeMark mark={marks?.theirs[position]} />
                <MiniCard cat={cat} card={foe.hero} />
                {foe.pro && <MiniCard cat={cat} card={foe.pro} signature={signs(foe.pro, foe.hero)} />}
              </>}
            </div>
          </li>
        );
      })}
    </ol>
  );
}

// Marca de vantagem (▲) ou desvantagem (▼) do herói da posição contra o time do outro lado (combate novo)
function EdgeMark({ mark }) {
  if (!mark) return null;
  const text = [mark.up ? `${mark.up} vantagem${mark.up > 1 ? "s" : ""}` : "", mark.down ? `${mark.down} desvantagem${mark.down > 1 ? "s" : ""}` : ""].filter(Boolean).join(" e ");
  return <span data-guide="challenge.marks" className={`vs-edge${mark.up >= mark.down ? " up" : " down"}`} title={text} role="img" aria-label={text}>{mark.up ? `▲${mark.up}` : ""}{mark.down ? `▼${mark.down}` : ""}</span>;
}

// Vantagens entre os heróis dos dois times, com o motivo e o ajuste de poder que a luta aplica (combate novo)
function CounterPanel({ cat, rows, edge, name }) {
  if (!rows.length) return null;
  const hero = (id) => cat.hero[id]?.name ?? id;
  const pct = (value) => `${value > 0 ? "+" : ""}${Math.round(value * 100)}%`;
  return (
    <section className="vs-counters" data-guide="challenge.counters" aria-label="Vantagens entre heróis">
      <h3>Vantagens entre heróis</h3>
      <ul>
        {rows.map((row) => (
          <li key={`${row.side}${row.pos}${row.vsPos}`} className={row.side}>
            <b>{hero(row.hero)}</b> {row.side === "mine" ? "tem vantagem sobre" : "leva vantagem sobre"} <b>{hero(row.vs)}</b>
            {row.reason ? `: ${row.reason}` : ""} <span className="muted">· {row.force === "strong" ? "forte" : "leve"} {pct(row.value)}</span>
          </li>
        ))}
      </ul>
      <p className="small muted">
        Ajuste de poder na luta: <b className={edge.mine >= 0 ? "ok" : ""}>você {pct(edge.mine)}</b> · {name} {pct(edge.theirs)}. Vale para os heróis que se enfrentam; cada lado soma no máximo 12%.
      </p>
    </section>
  );
}

// O time fica sempre à vista, em destaque, junto da tática (pedido do dono no playtest). O bônus conta os pros do time no deck.
function TeamPick({ cat, card, pros, onPick, onRemove, children }) {
  const stats = card && cardStats(cat, card);
  const count = card ? pros.filter((pro) => cat.pro[pro.card_id]?.team === card.card_id).length : 0;
  return (
    <div className={`challenge-lineup${card ? "" : " missing"}`}>
      {card ? (
        <button type="button" className={`challenge-teamcard${rarityFrame(card.rarity)}`} onClick={onPick}
          aria-label={`Trocar time: ${cat.team[card.card_id]?.name}, ${RARITY_LABEL[card.rarity]}`}>
          <BuildThumbnail cat={cat} card={card} width={44} height={32} />
          <span>
            <b>{cat.team[card.card_id]?.name}</b>
            <small className={count >= 2 ? "ok" : "muted"}>{count >= 2 ? `${count} pro-players do time: +${fmtPct(stats.bonusByCount[Math.min(count, 5)])}`
              : `${count} pro-player do time · o bônus pede 2`}</small>
          </span>
          <span className="challenge-teamcard-action">Trocar time</span>
        </button>
      ) : (
        <button type="button" className="primary challenge-teamcard" onClick={onPick}>+ Escolher time</button>
      )}
      {card && <button type="button" onClick={onRemove}>Remover time</button>}
      {children}
    </div>
  );
}

// Janela das lojas de um herói. É um <dialog> nativo: a loja e o seletor abrem por cima dele.
function HeroDialog({ title, onClose, children }) {
  const ref = useRef(null);
  useEffect(() => { if (!ref.current.open) ref.current.showModal(); }, []);
  return (
    <dialog ref={ref} className="hero-dialog" aria-label={title} onClose={onClose}
      onClick={(event) => { if (event.target === ref.current) ref.current.close(); }}>
      <div className="grid hero-dialog-body">
        <header className="row hero-dialog-head">
          <h3>{title}</h3>
          <button type="button" className="ghost icon" aria-label="Fechar lojas" onClick={() => ref.current.close()}><Glyph id="close" size={18} /></button>
        </header>
        {children}
      </div>
    </dialog>
  );
}

export default function Challenge({ ctx, decks, selected, mode, opponent, opponentDetails, opponentHeroes = [], opponentPros = [], opponentPower, career, training, tip, onCancel, onSaved, onStart }) {
  const { cat, confirm, setLeaveGuard, notify } = ctx;
  const [saved, setSaved] = useState(() => normalizeDeck(decks.find((deck) => String(deck.id) === selected) ?? decks[0]));
  const [draft, setDraft] = useState(saved);
  const [cards, setCards] = useState(null);
  const [cardError, setCardError] = useState("");
  const [position, setPosition] = useState(1);
  const [heroOpen, setHeroOpen] = useState(false);
  const [picker, setPicker] = useState(null);
  const [shop, setShop] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");
  const [showSavePrompt, setShowSavePrompt] = useState(false);
  const saveButton = useRef(null);
  const lock = useRef(false);
  const dirty = JSON.stringify(draft) !== JSON.stringify(saved);
  const provisional = draft.id === training?.deck.id;
  const guarded = useRef(dirty);
  guarded.current = dirty;
  const preview = result?.draft === draft ? result.preview : null;
  const previewError = result?.draft === draft ? result.error : null;
  const forecast = previewError ? null : result?.preview?.build;
  const level = relativeLevel(preview?.completo ? preview.potenciais.poder_efetivo : null, opponentPower);
  const slot = draft.slots.find((entry) => entry.position === position) ?? draft.slots[0];
  const available = useMemo(() => provisional && cards ? [...cards, ...training.loans] : cards, [cards, provisional, training]);
  const byId = useMemo(() => Object.fromEntries((available ?? []).map((card) => [card.id, card])), [available]);
  const guarding = defenseWarning(cat, draft, available);           // cartas na defesa não lutam (PLAN-DOTA86-067)
  const counters = useMemo(() => {                               // vantagens entre heróis (só com o combate novo)
    const mine = draft.slots.map((entry) => ({ pos: entry.position, hero: byId[entry.hero]?.card_id }));
    const theirs = opponentHeroes.map((hero, index) => ({ pos: index + 1, hero }));
    const rows = counterRows(cat, mine, theirs);
    return { rows, edge: counterEdge(cat, rows), marks: counterMarks(rows) };
  }, [cat, draft.slots, byId, opponentHeroes]);
  const choices = picker && available ? candidates(cat, available, draft, picker, picker.keep) : [];
  const reasons = new Map(choices.map(({ card, reason }) => [card.id, card.loan ? `Empréstimo · ${reason}` : reason]));

  useEffect(() => {
    setLeaveGuard(() => guarded.current);
    return () => setLeaveGuard(null);
  }, [setLeaveGuard]);
  useEffect(() => {
    let active = true;
    api("collection").then((collection) => { if (active) setCards(collection); }, (failure) => { if (active) setCardError(failure.message); });
    return () => { active = false; };
  }, []);
  useEffect(() => {
    if (!cards) return undefined;
    let active = true;
    const timer = setTimeout(() => {
      const { tactic, team_card, slots } = draft;
      api(provisional ? training.path : "decks/preview", { tactic, team_card, slots }).then(
        (next) => { if (active) setResult({ draft, preview: next }); },
        (failure) => { if (active) setResult({ draft, error: failure.message }); },
      );
    }, 250);
    return () => { active = false; clearTimeout(timer); };
  }, [draft, cards, provisional, training]);

  useEffect(() => {                                        // vendas que deixaram de valer saem, com aviso
    if (result?.draft !== draft) return;
    const cut = pruneSales(draft.slots, result.preview?.sequencia);
    if (!cut) return;
    setDraft((deck) => ({ ...deck, slots: cut.slots }));
    notify(droppedText(cat, cut.dropped));
  }, [result]); // eslint-disable-line react-hooks/exhaustive-deps

  const updateSlot = (patch) => setDraft((deck) => ({ ...deck, slots: deck.slots.map((entry) => entry.position === slot.position ? { ...entry, ...patch } : entry) }));
  const mayDiscard = () => !dirty || confirm({ title: "Descartar alterações?", confirmLabel: "Descartar alterações", danger: true,
    body: <p>As alterações em <b>{saved.name}</b> serão descartadas.</p> });
  const resetDraft = (deck) => {
    setSaved(deck);
    setDraft(deck);
    setShowSavePrompt(false);
    setError("");
  };
  const switchDeck = async (id) => {
    const next = decks.find((deck) => String(deck.id) === id);
    if (next && !lock.current && await mayDiscard()) resetDraft(normalizeDeck(next));
  };
  // Fechar com alterações pendentes oferece as três saídas; a formação sorteada do treino não é um deck para salvar.
  const cancel = async () => {
    if (lock.current) return;
    if (dirty) {
      const answer = await confirm({ title: "Fechar a preparação?", confirmLabel: "Descartar alterações", danger: true,
        saveLabel: provisional ? undefined : "Salvar", body: <p>Há alterações em <b>{saved.name}</b> que ainda não foram salvas.</p> });
      if (!answer || (answer === "save" && !await save())) return;
    }
    guarded.current = false;
    onCancel();
  };
  const run = async (action, fn) => {
    if (lock.current) return;
    lock.current = true;
    setBusy(action);
    setError("");
    try { await fn(); } catch (failure) { setError(failure.message); }
    finally { lock.current = false; setBusy(""); }
  };
  const save = async () => {
    let done = false;
    await run("save", async () => {
      const deck = normalizeDeck(await api("decks", draft));
      resetDraft(deck);
      onSaved(deck, preview?.potenciais?.poder_efetivo);
      notify("Deck salvo");
      window.dispatchEvent(new Event(GUIDE_CHANGED));
      done = true;
    });
    return done;
  };
  const start = () => {
    if (provisional) run("start", () => onStart(draft, true));
    else if (dirty) {
      setShowSavePrompt(true);
      saveButton.current?.focus();
    } else run("start", () => onStart(saved));
  };
  const pick = (card) => {
    const result = placeCard(cat, draft, card, picker.position, undefined, picker.queue);
    if (result.error) setError(result.error);
    else setDraft(result.deck);
  };
  const editCard = (kind, label, card, at = slot.position) => setPicker({ kind, title: label, position: at, keep: card });
  const swapHero = (at, card) => {
    setPosition(at);
    editCard("hero", "Escolher herói", card?.id, at);
  };
  const openHero = (at) => {
    setPosition(at);
    if (draft.slots.find((entry) => entry.position === at)?.hero) setHeroOpen(true);
    else editCard("hero", "Escolher herói", undefined, at);
  };
  // Loja da fase (B-018): a carta escolhida entra no fim da fila de onde a loja foi aberta e a preparação volta.
  const buy = (card, queue) => {
    const placed = placeCard(cat, draft, card, shop.position, undefined, queue);
    setShop(null);
    if (placed.error) setError(placed.error);
    else { setError(""); setDraft(placed.deck); }
  };

  return (
    <ChallengeModal titleId="challenge-title" onClose={cancel}>
    <div className="challenge">
      <header className="challenge-bar row">
        <div className="battle-art-heading">
          <img className="battle-heading-art" {...ownSet(OWN.battle.tactics)} width="48" height="48" alt="" />
          <div>
            <span className="small muted">{mode}</span>
            <h2 id="challenge-title">Preparar desafio</h2>
          </div>
        </div>
        <button type="button" className="ghost icon" aria-label="Fechar preparação" disabled={!!busy} onClick={cancel}>
          <Glyph id="close" size={18} />
        </button>
      </header>
      <div className="grid challenge-scroll">
      <div className="panel grid challenge-field">
        <div className="challenge-top">
        <header className="challenge-tools row">
          <label className="challenge-select">Seu deck
            <select value={saved.id} disabled={!!busy} onChange={(event) => switchDeck(event.target.value)}>
              {decks.map((deck) => <option key={deck.id} value={deck.id}>{deck.name}</option>)}
            </select>
          </label>
          {provisional && <button type="button" disabled={!!busy} onClick={() => run("draw", async () => {
            if (await mayDiscard()) resetDraft(normalizeDeck((await api(training.path)).deck));
          })}>Sortear formação</button>}
        </header>
        {cards && (
          <fieldset className="challenge-editor" disabled={!!busy}>
            <legend className="sr-only">Time e tática</legend>
            <TeamPick cat={cat} card={byId[draft.team_card]} pros={draft.slots.map((entry) => byId[entry.pro]).filter(Boolean)}
              onPick={() => editCard("team", "Escolher time", draft.team_card)} onRemove={() => setDraft({ ...draft, team_card: null })}>
              <label className="challenge-select">Tática
                <select value={draft.tactic} onChange={(event) => setDraft({ ...draft, tactic: event.target.value })}>
                  {Object.entries(cat.tactics).map(([id, name]) => <option key={id} value={id}>{name}</option>)}
                </select>
              </label>
              <span className="small muted challenge-tactic">{tint(tacticText(cat.rules, draft.tactic))}</span>
            </TeamPick>
          </fieldset>
        )}
        </div>
        {provisional && <span className="small muted">Cartas emprestadas só jogam no Pro Net e não recebem XP.</span>}
        {tip && <span className="small muted">{tip}</span>}

        {cardError && <p className="error" role="alert">Não foi possível carregar a coleção. {cardError}</p>}
        <section className="grid vs-board">
          <div className="vs-heads">
            <div className="vs-head">
              <h2>Seu time</h2>
              {preview?.completo && <span className="small challenge-power challenge-power-you">
                <Tip text={POWER_HELP}>Power Deck</Tip> <b>{format(preview.potenciais.poder_efetivo)}</b>
              </span>}
            </div>
            <div className="vs-head vs-head-theirs">
              <span className="small muted">Adversário</span>
              <h2 className={`pve-opponent-name ${level.tone}`}>{opponent}</h2>
              <div className="small muted">{opponentDetails}</div>
              {opponentPower != null && <span className="small challenge-power challenge-power-opponent">
                <Tip text={POWER_HELP}>Power Deck adversário</Tip> <b>{format(opponentPower)}</b>
              </span>}
              {opponentPower != null && level.tone !== "unknown" && <span className={`small pve-level ${level.tone}`}><b aria-hidden="true">{level.icon}</b> {level.label}</span>}
            </div>
          </div>
          <p className="small muted">Toque no herói ou no pro-player para trocar; toque no inventário para montar os itens. Os itens do adversário aparecem nas lojas da batalha.</p>
          {draft.slots.some((entry) => byId[entry.pro]?.loan || byId[entry.hero]?.loan) && <small className="muted">Há cartas emprestadas nesta formação.</small>}
          {!cards && !cardError && <Skeleton lines={4} />}
          <fieldset className="challenge-editor" disabled={!!busy}>
          <legend className="sr-only">Confronto por posição</legend>
          <Matchup cat={cat} marks={counters.marks} onHero={swapHero} onBag={openHero}
            onPro={(at, card) => editCard("pro", "Escolher pro-player", card?.id, at)}
            mine={cards && draft.slots.map((entry) => ({
              hero: byId[entry.hero], pro: byId[entry.pro], items: itemIds(entry).map((id) => byId[id]).filter(Boolean),
            }))}
            theirs={opponentHeroes.map((heroId, index) => {
              const pro = opponentPros[index];
              return {
                hero: { id: `opp-hero-${index}`, kind: "hero", card_id: heroId, rarity: pro?.hero_rarity ?? "common" },
                pro: pro && { id: `opp-pro-${index}`, kind: "pro", card_id: pro.id, rarity: pro.rarity ?? "common", level: pro.level, xp: null },
              };
            })} />
          </fieldset>
          <CounterPanel cat={cat} rows={counters.rows} edge={counters.edge} name={opponent} />
        </section>
        {previewError && <p className="error" role="status">Prévia indisponível. {previewError}</p>}
      </div>
      </div>

      {cards && heroOpen && (
        <HeroDialog title={`${cat.hero[byId[slot.hero]?.card_id]?.name ?? "Herói"} · Pos ${slot.position} · ${POS_NAME[slot.position]}`} onClose={() => setHeroOpen(false)}>
          <fieldset className="challenge-editor grid" disabled={!!busy}>
            <legend className="sr-only">Lojas do herói</legend>
            {error && <p className="error" role="alert">{error}</p>}
            <DeckBuild key={slot.position} cat={cat} slot={slot} byId={byId} forecast={forecast?.[slot.position]} onSlot={updateSlot}
              updating={result?.draft !== draft} forecastSlot={result?.draft.slots.find((entry) => entry.position === slot.position)}
              sequence={result?.preview?.sequencia?.[slot.position]}
              onAdd={(queue, title) => setPicker({ kind: "item", queue, title, position: slot.position })}
              onShop={(queue) => setShop({ queue, position: slot.position })}
              actions={<button type="button" disabled={!itemIds(slot).length}
                onClick={() => { setError(""); setDraft(clearItems(draft, slot.position)); }}>Limpar inventário</button>} />
          </fieldset>
        </HeroDialog>
      )}

      <footer className="panel challenge-footer">
        {error && <p className="error" role="alert">{error}</p>}
        {guarding && <p id="challenge-defense" className="error" role="status" data-challenge-defense>{guarding}</p>}
        {showSavePrompt && dirty && <p role="status">Salve ou descarte as alterações antes de iniciar a partida.</p>}
        <div className="row challenge-footer-actions">
          <button type="button" disabled={!!busy} onClick={cancel}>Voltar</button>
          {dirty && <button type="button" disabled={!!busy} onClick={async () => { if (await mayDiscard()) resetDraft(saved); }}>Descartar alterações</button>}
          {dirty && !provisional && <button type="button" ref={saveButton} disabled={!!busy} onClick={save}>{busy === "save" ? "Salvando…" : "Salvar alterações"}</button>}
          <button type="button" className="primary" {...(career ? { "data-guide": "pve.start" } : {})} disabled={!!busy || (provisional && !preview?.completo) || Boolean(guarding)} aria-describedby={guarding ? "challenge-defense" : undefined} onClick={start}>
            <Glyph id="swords" size={16} /> {busy === "start" ? "Iniciando…" : "Iniciar partida"}
          </button>
        </div>
      </footer>
      {cards && <ShopDialog shop={shop} cat={cat} cards={available} deck={draft} heroName={cat.hero[byId[slot.hero]?.card_id]?.name}
        positionName={POS_NAME[slot.position]} onClose={() => setShop(null)} onSwitch={(queue) => setShop({ ...shop, queue })} onPick={buy} />}
      <CardPicker open={!!picker} onClose={() => setPicker(null)} cat={cat} title={picker?.title}
        cards={choices.map(({ card }) => card)} reason={(card) => reasons.get(card.id)} onPick={pick}
        attributeFilter={picker?.kind === "item"} positionFilter={["pro", "hero"].includes(picker?.kind)} positionContext={picker?.position} />
    </div>
    </ChallengeModal>
  );
}
