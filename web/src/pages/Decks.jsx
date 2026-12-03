import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Card from "../Card.jsx";
import { api } from "../api.js";
import Lane from "../DeckLanes.jsx";
import { candidates, emptySlots, tacticText, placeCard, USE_CARD_KEY } from "../deck.js";
import { Glyph } from "../Icons.jsx";
import { GUIDE_CHANGED, useGuideProgress } from "../guide/Guide.jsx";
import DeckTips from "../guide/DeckTips.jsx";
import { CardPicker, EmptyState, Skeleton, Tabs } from "../ui.jsx";
import HelpLink from "../guide/HelpLink.jsx";
import PerkLock from "./workshop/PerkLock.jsx";
import { QuickRepairList } from "../quick.jsx";

// Montagem do deck (PLAN-DOTA86-008 §2.6, SPEC-DOTA86-009 fase 2): escalação em 5 lanes, seletor de carta em
// gaveta com o motivo da sugestão, linha do tempo de build e prévia ao vivo pelo motor (POST /api/decks/preview).
const blankDeck = (name = "Novo deck") => ({ id: null, name, tactic: "balanced", team_card: null, slots: emptySlots() });
const snap = (d) => JSON.stringify({ n: d.name, t: d.tactic, c: d.team_card, s: d.slots });

export default function Decks({ ctx }) {
  const { cat, notify, confirm, setLeaveGuard } = ctx;
  const [cards, setCards] = useState(null);
  const [decks, setDecks] = useState([]);
  const [deck, setDeck] = useState(blankDeck("Meu deck"));
  const [saved, setSaved] = useState(snap(blankDeck("Meu deck")));
  const [preview, setPreview] = useState(null);
  const [error, setError] = useState("");
  const [picker, setPicker] = useState(null);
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
    const full = { ...d, slots: d.slots.map((s) => ({ starting: [], items: [], ...s })) };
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
    const d = ds.find((x) => x.id === wanted) ?? (wanted ? null : ds[0]);
    if (d) open(d);
    const use = pending.current;
    if (!use) return;
    pending.current = false;
    sessionStorage.removeItem(USE_CARD_KEY);
    const card = cs.find((c) => c.id === use.id);
    if (!card) return;
    setDeck((cur) => {
      const r = placeCard(cat, cur, card, use.pos);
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
        .then((pv) => { if (alive) { setPreview(pv); setError(""); } })
        .catch((e) => { if (alive) setError(e.message); });
    }, 250);
    return () => { alive = false; clearTimeout(h); };
  }, [deck.tactic, deck.team_card, deck.slots, cards]);

  const byId = useMemo(() => Object.fromEntries((cards ?? []).map((c) => [c.id, c])), [cards]);
  const setSlot = (pos, patch) => setDeck((d) => ({ ...d, slots: d.slots.map((s) => (s.position === pos ? { ...s, ...patch } : s)) }));
  const moveItem = (pos, lst, from, to) => {
    const s = deck.slots.find((x) => x.position === pos);
    if (to < 0 || to >= s[lst].length || from === to) return;
    const arr = [...s[lst]];
    const [x] = arr.splice(from, 1);
    arr.splice(to, 0, x);
    setSlot(pos, { [lst]: arr });
  };

  const switchTo = async (next) => {
    if (dirty && !(await confirm({ title: "Trocar de deck sem salvar?", confirmLabel: "Descartar alterações", danger: true,
      body: <p>As alterações em <b>{deck.name}</b> ainda não foram salvas e vão se perder.</p> }))) return;
    if (next === "new") { const b = blankDeck(); setDeck(b); setSaved(snap(b)); setPreview(null); }
    else open(decks.find((d) => d.id === next));
  };

  const autofill = async () => {
    setError("");
    try {
      const fill = await api("decks/autofill", { tactic: deck.tactic });
      const next = { ...deck, slots: fill.slots, team_card: fill.team_card };
      fillSnap.current = snap(next);
      setDeck(next);
      const holes = fill.slots.filter((s) => !s.pro || !s.hero).length;
      notify(holes ? "Time montado com o que você tem: veja abaixo o que falta" : "Time montado com a sua coleção: confira e salve");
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
          {isDefense && <p className="small">Este deck é a sua <b>defesa na Ranked</b>: ela continua como está até você definir outra.</p>}
          {decks.length === 1 && <p className="small">É o seu único deck. Para jogar no Modo Carreira ou na Ranked você vai precisar montar outro.</p>}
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

  const pick = (card) => {
    const p = picker;
    if (p.kind === "team") setDeck((d) => ({ ...d, team_card: card.id }));
    else if (p.kind === "pro" || p.kind === "hero") setSlot(p.position, { [p.kind]: card.id });
    else {
      const lst = p.tier === "initial" ? "starting" : "items";
      const s = deck.slots.find((x) => x.position === p.position);
      setSlot(p.position, { [lst]: [...s[lst], card.id] });
    }
  };
  const cands = useMemo(() => (picker && cards ? candidates(cat, cards, deck, picker, picker.keep) : []), [picker, cards, cat, deck]);
  const reasons = useMemo(() => new Map(cands.map((x) => [x.card.id, x.reason])), [cands]);

  if (!cards) return <div className="grid"><h1>Decks</h1><Skeleton cards={5} /></div>;

  const empty = deck.slots.every((s) => !s.pro && !s.hero);
  const missing = preview?.faltam ?? deck.slots.flatMap((s) => [!s.pro && `Pos ${s.position}: pro-player`, !s.hero && `Pos ${s.position}: herói`].filter(Boolean));
  const power = preview?.completo ? preview.potenciais.poder_efetivo : null;
  // itens do deck aberto que estão desgastados (aviso + Reparar; mesma conta do servidor: pontos que faltam × preço)
  const per = ctx.me.prices.repair_per_point;
  const deckItems = deck.slots.flatMap((s) => [...(s.starting ?? []), ...(s.items ?? [])]).map((id) => byId[id]).filter(Boolean);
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
            {deck.id && <button type="button" className="small" disabled={!ctx.me.perks?.includes("repair_all") || ctx.me.fragments < wearCost || dirty} onClick={repairDeck}
              title={dirty ? "Salve o deck antes de reparar" : undefined}>Reparar · {wearCost} Fragmentos</button>}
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
          <small className="muted">{tacticText(cat.rules, deck.tactic)}</small>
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
          <button type="button" data-guide="decks.autofill" onClick={autofill}>Preencher com a coleção</button>
          {ctx.me.perks?.includes("deck_helper") && <button type="button" disabled={deck.slots.every((s) => !s.hero)} onClick={fillItems}>Preencher só os itens</button>}
          <button type="button" className="primary" data-guide="decks.save" disabled={missing.length > 0 || !dirty} onClick={save}
            title={missing.length ? `Falta: ${missing.join(", ")}` : dirty ? "" : "Nada para salvar"}>Salvar</button>
          {deck.id && (
            <button type="button" className="ghost small deck-delete" data-guide="decks.delete" onClick={remove}
              title="Excluir este deck (as cartas voltam para a coleção)">
              <Glyph id="close" size={14} /> Excluir deck
            </button>
          )}
        </div>
      </section>

      {empty && !ctx.me.has_cards ? (
        <div className="panel">
          <EmptyState icon="chest" text="Você ainda não tem cartas. Abra o pacote inicial na Loja: ele traz tudo para o primeiro time."
            action={{ label: "Ir para a Loja", onClick: () => ctx.go("loja"), guide: "decks.no-cards" }} />
        </div>
      ) : empty ? (
        <div className="panel">
          <EmptyState icon="swords" text="Este deck ainda está vazio. O jogo pode montar um time com as suas cartas, e você ajusta depois."
            action={{ label: "Montar meu time em 1 clique", onClick: autofill, guide: "decks.autofill" }} />
        </div>
      ) : (
        <>
          {missing.length > 0 && <p className="small muted" style={{ margin: 0 }}>Para salvar, falta: {missing.join(", ")}.</p>}
          {progress?.deck && !progress.deck.complete && <DeckTips deck={progress.deck} tour={ctx.guide} guide="decks.gaps" compact />}
          <div className="lanes" data-guide="decks.lanes">
            {deck.slots.map((s) => (
              <Lane key={s.position} cat={cat} slot={s} byId={byId} build={preview?.build?.[s.position]}
                lane={preview?.lanes?.[s.position]} setPicker={setPicker} setSlot={setSlot} moveItem={moveItem} />
            ))}
          </div>
          <p className="small muted" style={{ margin: 0 }}>
            A ordem dos itens é a ordem de compra. Iniciais: loja inicial ({cat.rules.starting_gold} de ouro) e fim do early.
            Completos: só na loja do late. A linha do tempo é uma estimativa com o ouro médio da posição.
          </p>
        </>
      )}

      <CardPicker open={!!picker} onClose={() => setPicker(null)} cat={cat} title={picker?.title}
        cards={cands.map((x) => x.card)} reason={(c) => reasons.get(c.id)} onPick={pick} />
    </div>
  );
}
