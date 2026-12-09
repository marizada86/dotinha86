import { tint } from "../tint.jsx";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Card from "../Card.jsx";
import { api } from "../api.js";
import { PHASES, PHASE_LABEL } from "../cardStats.js";
import DeckBuild, { BuildThumbnail } from "../DeckBuild.jsx";
import { candidates, emptySlots, itemIds, normalizeDeck, tacticText, placeCard, POS_NAME, USE_CARD_KEY } from "../deck.js";
import { saveDeck, savedDeck } from "../deckPower.jsx";
import { droppedText, pruneSales } from "../sales.js";
import ShopDialog from "../ShopDialog.jsx";
import { Glyph, PosGlyph } from "../Icons.jsx";
import { GUIDE_CHANGED, useGuideProgress } from "../guide/Guide.jsx";
import DeckTips from "../guide/DeckTips.jsx";
import { CardPicker, EmptyState, Skeleton, Tabs } from "../ui.jsx";
import HelpLink from "../guide/HelpLink.jsx";
import PerkLock, { LockedPerkButton } from "./workshop/PerkLock.jsx";
import { QuickRepairList } from "../quick.jsx";
import "../decks.css";

// Montagem do deck (PLAN-DOTA86-008 §2.6, SPEC-DOTA86-009 fase 2): escalação em 5 lanes, seletor de carta em
// gaveta com o motivo da sugestão, linha do tempo de build e prévia ao vivo pelo motor (POST /api/decks/preview).
const blankDeck = (name = "Novo deck") => ({ id: null, name, tactic: "balanced", team_card: null, slots: emptySlots() });
const snap = (d) => JSON.stringify({ n: d.name, t: d.tactic, c: d.team_card, s: d.slots });

function PositionCards({ cat, byId, slot, onPick }) {
  return [["pro", "Pro-player"], ["hero", "Herói"]].map(([kind, label]) => {
    const card = byId[slot[kind]];
    const definition = cat[kind][card?.card_id];
    const roleMismatch = definition && (kind === "pro"
      ? definition.position !== slot.position
      : !definition.positions.includes(slot.position));
    const open = () => onPick({ kind, position: slot.position, keep: slot[kind], title: `${label} · Pos ${slot.position}` });
    if (!card) {
      return (
        <button key={kind} type="button" className="deck-position-card" aria-label={`Escolher ${label}`} onClick={open}>
          <span className="deck-portrait-empty" aria-hidden="true">+</span>
          <span><small className="muted">{label}</small><strong>Escolher</strong></span>
        </button>
      );
    }
    return (                                                       // a carta inteira; clicar nela também troca
      <div key={kind} className="deck-position-slot">
        <Card cat={cat} card={card} onClick={open} />
        {roleMismatch && <small className="bad"><Glyph id="alert" size={12} /> Fora de posição</small>}
        <button type="button" className="small" aria-label={`Trocar ${label}: ${definition?.name}`} onClick={open}>Trocar {label}</button>
      </div>
    );
  });
}

function Formation({ cat, slots, byId, position, onSelect }) {
  return (
    <div className="deck-formation" role="group" aria-label="Posições do deck" data-guide="decks.lanes">
      {slots.map((slot) => {
        const pro = byId[slot.pro];
        const hero = byId[slot.hero];
        const proName = cat.pro[pro?.card_id]?.name ?? "Sem pro-player";
        const heroName = cat.hero[hero?.card_id]?.name ?? "Sem herói";
        const worn = itemIds(slot).filter((id) => byId[id]?.durability < byId[id]?.durability_max).length;
        return (
          <button type="button" key={slot.position} aria-pressed={position === slot.position} aria-controls="deck-position-editor"
            aria-label={`Pos ${slot.position} · ${POS_NAME[slot.position]} · ${proName} · ${heroName}${worn ? ` · ${worn} com desgaste` : ""}`}
            onClick={() => onSelect(slot.position)}>
            <span className="deck-formation-role"><PosGlyph pos={slot.position} size={16} /> <b>Pos {slot.position}</b></span>
            <span className="deck-formation-portraits">
              {[[pro, proName, "pro"], [hero, heroName, "hero"]].map(([card, name, kind]) => (
                <span key={kind} className="deck-formation-portrait">
                  {card ? <BuildThumbnail cat={cat} card={card} width={44} height={32} />
                    : <span className="deck-portrait-empty" aria-hidden="true">—</span>}
                  <span className="deck-formation-name" title={name}>{name}</span>
                </span>
              ))}
            </span>
            {worn > 0 && <span className="deck-formation-wear bad" aria-hidden="true" title="Itens com desgaste">
              <Glyph id="gear-broken" size={14} /> {worn}
            </span>}
          </button>
        );
      })}
    </div>
  );
}

export default function Decks({ ctx }) {
  const { cat, notify, confirm, setLeaveGuard } = ctx;
  const [cards, setCards] = useState(null);
  const [decks, setDecks] = useState([]);
  const [deck, setDeck] = useState(blankDeck("Meu deck"));
  const [saved, setSaved] = useState(snap(blankDeck("Meu deck")));
  const [preview, setPreview] = useState(null);
  const [position, setPosition] = useState(1);
  const [error, setError] = useState("");
  const [picker, setPicker] = useState(null);
  const [shop, setShop] = useState(null);                    // loja aberta: { queue, position }
  const [showSettings, setShowSettings] = useState(false);   // celular: nome e tática atrás de "Ajustes" (TELAS-r1)       // { kind, position?, tier?, keep?, title }
  const { progress } = useGuideProgress();         // dicas do colecionador (PLAN-DOTA86-013 D5)
  const dirty = snap(deck) !== saved;
  // resultado intacto do "Preencher": refazer custa um clique, então sair não pergunta (PLAN-DOTA86-013 D4:
  // o deck parcial do pacote não salva e o guia leva o jogador às ferramentas do colecionador)
  const fillSnap = useRef(null);

  // guarda de saída: sair da página com alterações pede confirmação
  const dirtyRef = useRef(false);
  dirtyRef.current = dirty && snap(deck) !== fillSnap.current;
  useEffect(() => { setLeaveGuard(() => dirtyRef.current); return () => setLeaveGuard(null); }, [setLeaveGuard]);

  const open = (d) => {
    const full = normalizeDeck(d);
    setDeck(full);
    setSaved(snap(full));
  };
  // "Usar no deck" da Coleção (USE_CARD_KEY): aplicado uma vez no rascunho aberto, sem salvar. Fora do endereço, para
  // recarregar ou voltar não repetir a troca.
  const pending = useRef(null);
  if (pending.current === null) pending.current = JSON.parse(sessionStorage.getItem(USE_CARD_KEY) ?? "false");
  const loadSeq = useRef(0);                  // só a carga mais nova vale (o React monta duas vezes no desenvolvimento)
  const load = useCallback(async (selectId) => {
    const seq = ++loadSeq.current;
    const [cs, ds] = await Promise.all([api("collection"), api("decks")]);
    if (seq !== loadSeq.current) return;
    setCards(cs);
    setDecks(ds);
    const wanted = selectId ?? Number(window.location.hash.split("?")[1]);
    const d = ds.find((x) => x.id === wanted) ?? (wanted ? null : ds.find((x) => String(x.id) === savedDeck()) ?? ds[0]);
    if (d) open(d);
    const use = pending.current;
    if (!use) return;
    pending.current = false;
    sessionStorage.removeItem(USE_CARD_KEY);
    const card = cs.find((c) => c.id === use.id);
    if (!card) return;
    setDeck((cur) => {
      const r = placeCard(cat, cur, card, use.pos, undefined, undefined, Object.fromEntries(cs.map((c) => [c.id, c])));
      if (r.error) { setError(r.error); return cur; }
      return r.deck;
    });
    notify("Carta colocada no deck: confira e salve");
  }, []);
  useEffect(() => { load().catch((e) => setError(e.message)); }, [load]);

  // prévia ao vivo: o motor recalcula o rascunho a cada mudança (sem salvar)
  useEffect(() => {
    if (!cards) return undefined;
    if (deck.slots.every((s) => !s.hero)) { setPreview(null); return undefined; }
    let alive = true;
    const h = setTimeout(() => {
      api("decks/preview", { tactic: deck.tactic, team_card: deck.team_card, slots: deck.slots })
        .then((pv) => { if (alive) { setPreview({ pv, slots: deck.slots, tactic: deck.tactic, team: deck.team_card }); setError(""); } })
        .catch((e) => { if (alive) setError(e.message); });
    }, 250);
    return () => { alive = false; clearTimeout(h); };
  }, [deck.tactic, deck.team_card, deck.slots, cards]);
  // mudar as listas tira as vendas que deixaram de valer, com aviso (SPEC-DOTA86-075-D S8)
  useEffect(() => {
    if (!preview || preview.slots !== deck.slots) return;
    const cut = pruneSales(deck.slots, preview.pv.sequencia);
    if (!cut) return;
    setDeck((d) => ({ ...d, slots: cut.slots }));
    notify(droppedText(cat, cut.dropped));
  }, [preview]); // eslint-disable-line react-hooks/exhaustive-deps

  const byId = useMemo(() => Object.fromEntries((cards ?? []).map((c) => [c.id, c])), [cards]);
  const setSlot = (pos, patch) => setDeck((d) => ({ ...d, slots: d.slots.map((s) => (s.position === pos ? { ...s, ...patch } : s)) }));

  const switchTo = async (next) => {
    if (dirty && !(await confirm({ title: "Trocar de deck sem salvar?", confirmLabel: "Descartar alterações", danger: true,
      body: <p>As alterações em <b>{deck.name}</b> ainda não foram salvas e vão se perder.</p> }))) return;
    setPosition(1);
    if (next === "new") { const b = blankDeck(); setDeck(b); setSaved(snap(b)); setPreview(null); }
    else {
      open(decks.find((d) => d.id === next));
      saveDeck(next);
    }
  };

  const autofill = async () => {
    setError("");
    try {
      const fill = await api("decks/autofill", { tactic: deck.tactic });
      const next = normalizeDeck({ ...deck, slots: fill.slots, team_card: fill.team_card });
      const ok = await confirm({
        title: "Sugestão de time",
        confirmLabel: "Usar sugestão",
        body: <>
          <p>Montada com as cartas que você possui para a tática <b>{cat.tactics[deck.tactic]}</b>. Ao usar, ela substitui o rascunho atual; o deck salvo só muda depois de <b>Salvar</b>.</p>
          <ul>{fill.slots.map((slot) => {
            const pro = byId[slot.pro];
            const hero = byId[slot.hero];
            return <li key={slot.position}>Pos {slot.position}: {cat.pro[pro?.card_id]?.name ?? "sem pro-player"} · {cat.hero[hero?.card_id]?.name ?? "sem herói"}</li>;
          })}</ul>
          <p>Escolha “Usar sugestão” para revisar o rascunho, ou “Cancelar” para manter tudo como está.</p>
        </>,
      });
      if (!ok) return;
      fillSnap.current = snap(next);
      setDeck(next);
      const holes = fill.slots.filter((s) => !s.pro || !s.hero).length;
      notify(holes ? "Sugestão aplicada ao rascunho: confira o que falta" : "Sugestão aplicada ao rascunho: confira e salve");
    } catch (e) { setError(e.message); }
  };

  const fillItems = async () => {
    setError("");
    try {
      const got = await api("decks/fill-items", { tactic: deck.tactic, slots: deck.slots });
      setDeck((d) => ({ ...d, slots: d.slots.map((s) => ({ ...s, ...got.find((g) => g.position === s.position) })) }));
      notify("Itens refeitos: confira e salve");
    } catch (e) { setError(e.message); }
  };

  const save = async () => {
    setError("");
    try {
      const d = await api("decks", deck);
      saveDeck(d.id);
      notify("Deck salvo");
      setSaved(snap({ ...deck, id: d.id }));
      await load(d.id);
      window.dispatchEvent(new Event(GUIDE_CHANGED));
      ctx.refresh();                                  // conquista Deck completo aparece no aviso do topo
    } catch (e) { setError(e.message); }
  };

  // Excluir deck (PLAN-DOTA86-022 N2): confirma dizendo o que acontece; as cartas voltam à coleção e o histórico fica.
  const remove = async () => {
    if (!deck.id) return;
    setError("");
    const def = await api("pvp/defense").catch(() => null);
    const isDefense = def?.defense?.deck === deck.id;
    const ok = await confirm({ title: "Excluir o deck?", confirmLabel: `Excluir ${deck.name || "deck"}`, danger: true, irreversible: true,
      body: (
        <>
          <p><b>{deck.name || "Sem nome"}</b> será excluído. As cartas dele continuam na sua coleção e as partidas antigas ficam no histórico.</p>
          {isDefense && <p className="small">Este deck é a sua <b>defesa no Competitivo</b>: ela continua como está até você definir outra.</p>}
          {decks.length === 1 && <p className="small">É o seu único deck salvo. Alguns desafios da Carreira e o Competitivo exigem um deck salvo.</p>}
        </>
      ) });
    if (!ok) return;
    try {
      const gone = await api(`decks/${deck.id}`, {}, "DELETE");
      notify(`Deck excluído: ${gone.name}`);
      const ds = await api("decks");
      setDecks(ds);
      fillSnap.current = null;
      if (ds.length) open(ds[0]);
      else { const b = blankDeck("Meu deck"); setDeck(b); setSaved(snap(b)); setPreview(null); }
      window.dispatchEvent(new Event(GUIDE_CHANGED));
      ctx.refresh();
    } catch (e) { setError(e.message); }
  };

  const buy = (card, queue) => {
    const next = placeCard(cat, deck, card, shop.position, undefined, queue);
    setShop(null);
    if (next.error) setError(next.error);
    else setDeck(next.deck);
  };

  const pick = (card) => {
    const next = placeCard(cat, deck, card, picker.position, undefined, picker.queue);
    if (next.error) setError(next.error);
    else setDeck(next.deck);
  };
  const cands = useMemo(() => (picker && cards ? candidates(cat, cards, deck, picker, picker.keep) : []), [picker, cards, cat, deck]);
  const reasons = useMemo(() => new Map(cands.map((x) => [x.card.id, x.reason])), [cands]);

  if (!cards) return <div className="grid"><h1>Decks</h1>{error ? <p className="error" role="alert">{error}</p> : <Skeleton cards={5} />}</div>;

  const empty = deck.slots.every((s) => !s.pro && !s.hero);
  const missing = deck.slots.flatMap((s) => [!s.pro && `Pos ${s.position}: pro-player`, !s.hero && `Pos ${s.position}: herói`].filter(Boolean));
  const fresh = preview?.slots === deck.slots && preview.tactic === deck.tactic && preview.team === deck.team_card;
  const power = fresh && preview.pv.completo ? preview.pv.potenciais.poder_efetivo : null;
  const slot = deck.slots.find((entry) => entry.position === position) ?? deck.slots[0];
  const lanePower = fresh ? preview.pv.lanes?.[slot.position] : null;
  const saveHint = missing.length ? `Para salvar, faltam ${missing.length} cartas.` : !dirty ? "Deck salvo. Edite uma posição para fazer mudanças." : "";
  // itens do deck aberto que estão desgastados (aviso + Reparar; mesma conta do servidor: pontos que faltam × preço)
  const per = ctx.me.prices.repair_per_point;
  const deckItems = deck.slots.flatMap(itemIds).map((id) => byId[id]).filter(Boolean);
  const wornItems = deckItems.filter((c) => c.durability < c.durability_max);
  const wearCost = wornItems.reduce((n, c) => n + (c.durability_max - c.durability) * per, 0);
  const repairDeck = async () => {
    const ok = await confirm({ sure: "reparos", title: "Reparar o deck", confirmLabel: `Reparar por ${wearCost} Fragmentos`,
      body: <p>Todos os itens do deck <b>{deck.name}</b> voltam à durabilidade máxima por <b>{wearCost} Fragmentos</b> (você tem {ctx.me.fragments}).</p> });
    if (!ok) return;
    try {
      await api(`decks/${deck.id}/auto-repair`, { expected_cost: wearCost });
      notify("Deck reparado");
      await load(deck.id);
      ctx.refresh();
    } catch (e) { setError(e.message); }
  };

  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div className="row page-head"><h1 style={{ margin: 0 }}>Decks</h1><HelpLink ctx={ctx} place="decks" /></div>
        <button type="button" disabled={decks.length >= ctx.me.deck_slots} onClick={() => switchTo("new")}>+ Novo deck</button>
      </div>
      {decks.length > 0 && (
        <Tabs label="Seus decks" value={deck.id ?? "new"} onChange={switchTo}
          tabs={[...decks.map((d) => ({ id: d.id, label: d.name })), ...(deck.id ? [] : [{ id: "new", label: deck.name || "Novo deck" }])]} />
      )}
      {decks.length >= ctx.me.deck_slots && (
        <p className="small muted" style={{ margin: 0 }}>
          Vagas de deck: {decks.length} de {ctx.me.deck_slots}. {ctx.me.deck_slots < 10 && <>Para ter outro, <a href="#/combate?bancada">compre uma vaga na Bancada</a> ou exclua um.</>}
        </p>
      )}
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      {wornItems.length > 0 && (
        <div className="panel row deck-wear" role="status" style={{ justifyContent: "space-between" }}>
          <span className="bad"><Glyph id="gear-broken" size={14} /> {wornItems.length} {wornItems.length === 1 ? "item deste deck está desgastado" : "itens deste deck estão desgastados"}</span>
          <span className="row">
            {deck.id && <LockedPerkButton ctx={ctx} perk="repair_all">
              <button type="button" className="small" disabled={!ctx.me.perks?.includes("repair_all") || ctx.me.fragments < wearCost || dirty} onClick={repairDeck}
                title={dirty ? "Salve o deck antes de reparar" : undefined}>Reparar · {wearCost} Fragmentos</button>
            </LockedPerkButton>}
            <a className="small" href="#/combate?reparo">Outras formas de reparar</a>
          </span>
          {!ctx.me.perks?.includes("repair_all") && <PerkLock names={["Bancada de reparo"]} />}
          {deck.id && !dirty && <QuickRepairList ctx={ctx} ids={wornItems.map((c) => c.id)} onDone={() => load(deck.id)} />}
        </div>
      )}

      <section className={`panel deck-head ${showSettings ? "settings-open" : ""}`} aria-label="Deck" data-guide="decks.head">
        <button type="button" className="ghost deck-settings-toggle" aria-expanded={showSettings} aria-controls="deck-settings-name deck-settings-tactic"
          onClick={() => setShowSettings((v) => !v)}>
          <span className="deck-settings-sum"><b>{deck.name || "Sem nome"}</b> · {cat.tactics[deck.tactic]}</span>
          <span className="small"><Glyph id={showSettings ? "close" : "menu"} size={14} /> Ajustes</span>
        </button>
        <label className="field deck-setting" id="deck-settings-name">
          <span>Nome</span>
          <input value={deck.name} maxLength={60} onChange={(e) => setDeck({ ...deck, name: e.target.value })} />
        </label>
        <label className="field deck-setting" id="deck-settings-tactic" data-guide="decks.tactic">
          <span>Tática</span>
          <select value={deck.tactic} onChange={(e) => setDeck({ ...deck, tactic: e.target.value })}>
            {Object.entries(cat.tactics).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
          </select>
          <small className="muted">{tint(tacticText(cat.rules, deck.tactic))}</small>
        </label>
        <div className="field">
          <span>Carta de time</span>
          {deck.team_card && byId[deck.team_card] ? (
            <div className="team-pick">
              <Card size="s" cat={cat} card={byId[deck.team_card]}
                onClick={() => setPicker({ kind: "team", keep: deck.team_card, title: "Carta de time" })} />
              <button type="button" className="ghost small" onClick={() => setDeck({ ...deck, team_card: null })}>tirar</button>
            </div>
          ) : (
            <button type="button" onClick={() => setPicker({ kind: "team", title: "Carta de time" })}>Escolher carta de time</button>
          )}
        </div>
        <div className="deck-actions">
          <span className="power" data-guide="decks.power" title="Soma do poder das 5 lanes nas 3 fases, com a build completa">
            Poder <b>{power != null ? power.toLocaleString("pt-BR") : "—"}</b>
          </span>
          {dirty && <span className="tag warn">alterações não salvas</span>}
          <button type="button" data-guide="decks.autofill" onClick={autofill}>Sugerir time</button>
          {ctx.me.perks?.includes("deck_helper") && <button type="button" disabled={deck.slots.every((s) => !s.hero)} onClick={fillItems}>Preencher só os itens</button>}
          {!empty && <button type="button" className="primary" data-guide="decks.save" disabled={missing.length > 0 || !dirty} onClick={save}
            aria-describedby={saveHint ? "deck-save-hint" : undefined}>Salvar</button>}
          {deck.id && (
            <details className="deck-management">
              <summary>Gerenciar deck</summary>
              <button type="button" className="danger small" data-guide="decks.delete" onClick={remove}
                title="Excluir este deck (as cartas voltam para a coleção)">
                <Glyph id="close" size={14} /> Excluir deck
              </button>
            </details>
          )}
        </div>
        {!empty && saveHint && <p id="deck-save-hint" className="small muted deck-save-hint">{saveHint}</p>}
      </section>

      {empty && !ctx.me.has_cards ? (
        <div className="panel">
          <EmptyState icon="chest" text="Você ainda não tem cartas. Abra o pacote inicial na Loja: ele traz tudo para o primeiro time."
            action={{ label: "Ir para a Loja", onClick: () => ctx.go("loja"), guide: "decks.no-cards" }} />
        </div>
      ) : (
        <section className="deck-lineup grid" aria-label="Formação e itens">
          <Formation cat={cat} slots={deck.slots} byId={byId} position={position} onSelect={setPosition} />
          <section className="panel deck-position-editor" id="deck-position-editor" aria-labelledby="deck-position-title">
            <h2 id="deck-position-title"><PosGlyph pos={slot.position} size={20} /> Pos {slot.position} · {POS_NAME[slot.position]}</h2>
            <div className="deck-workbench">
              <div className="deck-workbench-side">
                <div className="deck-position-cards">
                  <PositionCards cat={cat} byId={byId} slot={slot} onPick={setPicker} />
                </div>
              </div>
              <DeckBuild key={slot.position} cat={cat} slot={slot} byId={byId} forecast={preview?.pv.build?.[slot.position]}
                forecastSlot={preview?.slots.find((entry) => entry.position === slot.position)}
                sequence={preview?.pv.sequencia?.[slot.position]}
                updating={Boolean(slot.hero) && !fresh} onSlot={(patch) => setSlot(slot.position, patch)}
                onShop={(queue) => setShop({ queue, position: slot.position })} editor />
            </div>
          </section>
          {(missing.length > 0 || (progress?.deck && !progress.deck.complete)) && (
            <details className="panel deck-build-help" open={ctx.touring ? true : undefined}>
              <summary>Revisar formação{missing.length > 0 ? ` · faltam ${missing.length} cartas para salvar` : ""}</summary>
              {missing.length > 0 && <p className="small muted">{missing.join(" · ")}</p>}
              {progress?.deck && !progress.deck.complete && <DeckTips deck={progress.deck} tour={ctx.guide} guide="decks.gaps" compact />}
            </details>
          )}
          <details className="panel deck-build-help deck-info">
            <summary>Informações</summary>
            {lanePower && <>
              <h3>Poder da posição · Pos {slot.position}</h3>
              <p className="small muted">Sinergia · {lanePower.sinergia}</p>
              <div className="row small">
                {PHASES.map((phase) => <span key={phase}>{PHASE_LABEL[phase]} <b>{Math.round(lanePower.poder[phase])}</b></span>)}
              </div>
            </>}
            <h3>Como as compras são previstas</h3>
            <p className="small muted">A ordem dos itens define a prioridade. A previsão usa o ouro médio da posição. Compras em partida podem variar.</p>
          </details>
        </section>
      )}

      <ShopDialog shop={shop} cat={cat} cards={cards} deck={deck} heroName={cat.hero[byId[slot.hero]?.card_id]?.name}
        positionName={POS_NAME[slot.position]} onClose={() => setShop(null)} onSwitch={(queue) => setShop({ ...shop, queue })} onPick={buy} />

      <CardPicker open={!!picker} onClose={() => setPicker(null)} cat={cat} title={picker?.title}
        cards={cands.map((x) => x.card)} reason={(c) => reasons.get(c.id)} onPick={pick}
        attributeFilter={picker?.kind === "item"} positionFilter={["pro", "hero"].includes(picker?.kind)} positionContext={picker?.position} />
    </div>
  );
}
