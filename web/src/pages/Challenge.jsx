import { tint } from "../tint.jsx";
import { useEffect, useMemo, useRef, useState } from "react";
import { api } from "../api.js";
import Card from "../Card.jsx";
import DeckBuild, { BuildThumbnail } from "../DeckBuild.jsx";
import { CardSlot } from "../DeckLanes.jsx";
import { Glyph, PosGlyph } from "../Icons.jsx";
import { candidates, clearItems, itemIds, normalizeDeck, placeCard, POS_NAME, tacticText } from "../deck.js";
import { defenseWarning } from "../defense.js";
import { GUIDE_CHANGED } from "../guide/Guide.jsx";
import { relativeLevel } from "../powerLevel.js";
import ShopDialog from "../ShopDialog.jsx";
import Tip from "../Tip.jsx";
import { CardPicker, Skeleton } from "../ui.jsx";
import ChallengeModal from "./ChallengeModal.jsx";

const format = (number) => Math.round(number).toLocaleString("pt-BR");
const POWER_HELP = "Power Deck soma a força das cinco posições nas três fases, com cartas, itens, níveis e tática. Serve para comparar times; não é chance de vitória.";

// A mesma fileira para os dois lados, com as cartas completas (PLAN-DOTA86-074, ajuste do playtest). Do seu lado, tocar no
// pro troca o pro; tocar no herói ou no inventário abre as lojas daquele herói.
function TeamRow({ cat, columns, label, onPro, onHero }) {
  const size = cat.rules.max_items ?? 6;
  return (
    <div className="challenge-team" role="list" aria-label={label}>
      {columns.map(({ position, hero, pro, items }) => {
        const name = hero ? cat.hero[hero.card_id]?.name ?? hero.card_id : "Sem herói";
        const shown = items.slice(0, size);
        const bag = (
          <>
            <span className="sr-only">{shown.length ? shown.map((card) => cat.item[card.card_id]?.name).join(", ") : "Sem itens"}</span>
            {Array.from({ length: size }, (_, i) => (shown[i]
              ? <BuildThumbnail key={i} cat={cat} card={shown[i]} width={40} height={30} />
              : <i key={i} aria-hidden="true" />))}
          </>
        );
        return (
          <div className="challenge-column" role="listitem" key={position}>
            <span className="challenge-column-pos"><PosGlyph pos={position} size={12} /> Pos {position} · {POS_NAME[position]}</span>
            {pro ? <Card cat={cat} card={pro} onClick={onPro && (() => onPro(position, pro))} />
              : <button type="button" className="slot-empty" disabled={!onPro} onClick={() => onPro(position)}>+ Pro-player</button>}
            {hero ? <Card cat={cat} card={hero} onClick={onHero && (() => onHero(position))} />
              : <button type="button" className="slot-empty" disabled={!onHero} onClick={() => onHero(position)}>+ Herói</button>}
            {onHero ? <button type="button" className="challenge-bag" data-bag={position} aria-label={`Inventário e lojas de ${name}`} onClick={() => onHero(position)}>{bag}</button>
              : <span className="challenge-bag" role="group" aria-label={`Itens de ${name}`}>{bag}</span>}
          </div>
        );
      })}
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
  const [lineup, setLineup] = useState(false);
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
  const cancel = async () => {
    if (!lock.current && await mayDiscard()) {
      guarded.current = false;
      onCancel();
    }
  };
  const run = async (action, fn) => {
    if (lock.current) return;
    lock.current = true;
    setBusy(action);
    setError("");
    try { await fn(); } catch (failure) { setError(failure.message); }
    finally { lock.current = false; setBusy(""); }
  };
  const save = () => run("save", async () => {
    const deck = normalizeDeck(await api("decks", draft));
    resetDraft(deck);
    onSaved(deck, preview?.potenciais?.poder_efetivo);
    notify("Deck salvo");
    window.dispatchEvent(new Event(GUIDE_CHANGED));
  });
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
        <div>
          <span className="small muted">{mode}</span>
          <h2 id="challenge-title">Preparar desafio</h2>
        </div>
        <button type="button" className="ghost icon" aria-label="Fechar preparação" disabled={!!busy} onClick={cancel}>
          <Glyph id="close" size={18} />
        </button>
      </header>
      <div className="grid challenge-scroll">
      <div className="panel grid challenge-field">
        <header className="challenge-tools row">
          <label className="challenge-select">Seu deck
            <select value={saved.id} disabled={!!busy} onChange={(event) => switchDeck(event.target.value)}>
              {decks.map((deck) => <option key={deck.id} value={deck.id}>{deck.name}</option>)}
            </select>
          </label>
          {provisional && <button type="button" disabled={!!busy} onClick={() => run("draw", async () => {
            if (await mayDiscard()) resetDraft(normalizeDeck((await api(training.path)).deck));
          })}>Sortear formação</button>}
          <button type="button" aria-expanded={lineup} aria-controls="challenge-lineup" disabled={!cards} onClick={() => setLineup(!lineup)}>Time e tática</button>
          {preview?.completo && <span className="small challenge-power challenge-power-you">
            <Tip text={POWER_HELP}>Power Deck</Tip> <b>{format(preview.potenciais.poder_efetivo)}</b>
          </span>}
        </header>
        {provisional && <span className="small muted">Cartas emprestadas só jogam no Pro Net e não recebem XP.</span>}
        {tip && <span className="small muted">{tip}</span>}
        {cards && (
          <fieldset className="challenge-editor grid" id="challenge-lineup" hidden={!lineup} disabled={!!busy}>
            <legend className="sr-only">Time e tática</legend>
            <div className="row">
              <CardSlot cat={cat} card={byId[draft.team_card]} label="Escolher time" onPick={() => editCard("team", "Escolher time", draft.team_card)} />
              {draft.team_card && <button type="button" onClick={() => setDraft({ ...draft, team_card: null })}>Remover time</button>}
              <label className="challenge-select">Tática
                <select value={draft.tactic} onChange={(event) => setDraft({ ...draft, tactic: event.target.value })}>
                  {Object.entries(cat.tactics).map(([id, name]) => <option key={id} value={id}>{name}</option>)}
                </select>
              </label>
            </div>
            <span className="small muted">{tint(tacticText(cat.rules, draft.tactic))}</span>
          </fieldset>
        )}

        <section className="grid challenge-opponent">
          <div className="row challenge-opponent-head">
            <span className="small muted">Adversário</span>
            <h2 className={`pve-opponent-name ${level.tone}`}>{opponent}</h2>
            <div className="small muted">{opponentDetails}</div>
            {opponentPower != null && <span className="small challenge-power challenge-power-opponent">
              <Tip text={POWER_HELP}>Power Deck adversário</Tip> <b>{format(opponentPower)}</b>
            </span>}
            {opponentPower != null && level.tone !== "unknown" && <span className={`small pve-level ${level.tone}`}><b aria-hidden="true">{level.icon}</b> {level.label}</span>}
          </div>
          {opponentHeroes.length > 0 && <>
            <p className="small muted">Os itens do adversário aparecem nas lojas da batalha.</p>
            <TeamRow cat={cat} label="Heróis e pro-players do adversário" columns={opponentHeroes.map((heroId, index) => {
              const pro = opponentPros[index];
              return {
                position: index + 1,
                hero: { id: `opp-hero-${index}`, kind: "hero", card_id: heroId, rarity: pro?.hero_rarity ?? "common" },
                pro: pro && { id: `opp-pro-${index}`, kind: "pro", card_id: pro.id, rarity: pro.rarity ?? "common", level: pro.level, xp: null },
                items: [],
              };
            })} />
          </>}
        </section>

        {cardError && <p className="error" role="alert">Não foi possível carregar a coleção. {cardError}</p>}
        {!cards && !cardError && <Skeleton lines={4} />}
        {cards && (
          <fieldset className="challenge-editor grid challenge-mine" disabled={!!busy}>
            <legend className="sr-only">Seu time</legend>
            <h2>Seu time</h2>
            <p className="small muted">Toque no herói ou no inventário para montar os itens; toque no pro-player para trocar.</p>
            {(draft.slots.some((entry) => byId[entry.pro]?.loan || byId[entry.hero]?.loan)) && <small className="muted">Há cartas emprestadas nesta formação.</small>}
            <TeamRow cat={cat} label="Seus heróis, pro-players e itens" onHero={openHero}
              onPro={(at, card) => editCard("pro", "Escolher pro-player", card?.id, at)}
              columns={draft.slots.map((entry) => ({
                position: entry.position, hero: byId[entry.hero], pro: byId[entry.pro],
                items: itemIds(entry).map((id) => byId[id]).filter(Boolean),
              }))} />
          </fieldset>
        )}
        {previewError && <p className="error" role="status">Prévia indisponível. {previewError}</p>}
      </div>
      </div>

      {cards && heroOpen && (
        <HeroDialog title={`${cat.hero[byId[slot.hero]?.card_id]?.name ?? "Herói"} · Pos ${slot.position} · ${POS_NAME[slot.position]}`} onClose={() => setHeroOpen(false)}>
          <fieldset className="challenge-editor grid" disabled={!!busy}>
            <legend className="sr-only">Lojas do herói</legend>
            <div className="row">
              <button type="button" onClick={() => editCard("hero", "Escolher herói", slot.hero)}>Trocar herói</button>
              <button type="button" onClick={() => editCard("pro", "Escolher pro-player", slot.pro)}>Trocar pro-player</button>
            </div>
            {error && <p className="error" role="alert">{error}</p>}
            <DeckBuild key={slot.position} cat={cat} slot={slot} byId={byId} forecast={forecast?.[slot.position]} onSlot={updateSlot}
              updating={result?.draft !== draft} forecastSlot={result?.draft.slots.find((entry) => entry.position === slot.position)}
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
