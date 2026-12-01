import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Card from "../Card.jsx";
import { api } from "../api.js";
import { PHASES, PHASE_LABEL } from "../cardStats.js";
import { POS_NAME, SYNERGY_TAG, candidates, emptySlots, tacticText } from "../deck.js";
import { Glyph, PosGlyph } from "../Icons.jsx";
import { CardPicker, EmptyState, Skeleton, Tabs } from "../ui.jsx";

// Montagem do deck (PLAN-DOTA86-008 §2.6, SPEC-DOTA86-009 fase 2): escalação em 5 lanes, seletor de carta em
// gaveta com o motivo da sugestão, linha do tempo de build e prévia ao vivo pelo motor (POST /api/decks/preview).
const TOWER = { early: "tower-1", mid: "tower-2", late: "tower-3" };
const MILESTONES = [
  ["inicial", "Loja inicial", "tower-1"],
  ["fim do early", "Fim do early", "tower-2"],
  ["late", "Loja do late", "tower-3"],
];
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
  const [picker, setPicker] = useState(null);       // { kind, position?, tier?, keep?, title }
  const dirty = snap(deck) !== saved;

  // guarda de saída: sair da página com alterações pede confirmação
  const dirtyRef = useRef(false);
  dirtyRef.current = dirty;
  useEffect(() => { setLeaveGuard(() => dirtyRef.current); return () => setLeaveGuard(null); }, [setLeaveGuard]);

  const open = (d) => {
    const full = { ...d, slots: d.slots.map((s) => ({ starting: [], items: [], ...s })) };
    setDeck(full);
    setSaved(snap(full));
  };
  const load = useCallback(async (selectId) => {
    const [cs, ds] = await Promise.all([api("collection"), api("decks")]);
    setCards(cs);
    setDecks(ds);
    const wanted = selectId ?? Number(window.location.hash.split("?")[1]);
    const d = ds.find((x) => x.id === wanted) ?? (wanted ? null : ds[0]);
    if (d) open(d);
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
      setDeck((d) => ({ ...d, slots: fill.slots, team_card: fill.team_card }));
      notify("Time montado com a sua coleção: confira e salve");
    } catch (e) { setError(e.message); }
  };

  const save = async () => {
    setError("");
    try {
      const d = await api("decks", deck);
      notify("Deck salvo");
      setSaved(snap({ ...deck, id: d.id }));
      await load(d.id);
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
  const missing = preview?.faltam ?? deck.slots.flatMap((s) => [!s.pro && `Pos ${s.position}: pro`, !s.hero && `Pos ${s.position}: herói`].filter(Boolean));
  const power = preview?.completo ? preview.potenciais.poder_efetivo : null;

  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h1 style={{ margin: 0 }}>Decks</h1>
        <button type="button" onClick={() => switchTo("new")}>+ Novo deck</button>
      </div>
      {decks.length > 0 && (
        <Tabs label="Seus decks" value={deck.id ?? "new"} onChange={switchTo}
          tabs={[...decks.map((d) => ({ id: d.id, label: d.name })), ...(deck.id ? [] : [{ id: "new", label: deck.name || "Novo deck" }])]} />
      )}
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}

      <section className="panel deck-head" aria-label="Deck" data-guide="decks.head">
        <label className="field">
          <span>Nome</span>
          <input value={deck.name} maxLength={60} onChange={(e) => setDeck({ ...deck, name: e.target.value })} />
        </label>
        <label className="field" data-guide="decks.tactic">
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
          <button type="button" className="primary" data-guide="decks.save" disabled={missing.length > 0 || !dirty} onClick={save}
            title={missing.length ? `Falta: ${missing.join(", ")}` : dirty ? "" : "Nada para salvar"}>Salvar</button>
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

function Lane({ cat, slot, byId, build, lane, setPicker, setSlot, moveItem }) {
  const pos = slot.position;
  const title = `Pos ${pos} · ${POS_NAME[pos]}`;
  return (
    <section className="lane" aria-label={title}>
      <header className="lane-head"><PosGlyph pos={pos} size={18} /> <b>Pos {pos}</b> <span className="muted">{POS_NAME[pos]}</span></header>

      <CardSlot cat={cat} card={byId[slot.pro]} label="Escolher pro"
        onPick={() => setPicker({ kind: "pro", position: pos, keep: slot.pro, title: `Pro para a ${title}` })} />
      <CardSlot cat={cat} card={byId[slot.hero]} label="Escolher herói"
        onPick={() => setPicker({ kind: "hero", position: pos, keep: slot.hero, title: `Herói para a ${title}` })} />

      {lane && (
        <div className="lane-power">
          <span className={`tag ${SYNERGY_TAG(lane.sinergia)}`}>{lane.sinergia}</span>
          <div className="mini-trio" aria-label="Poder da lane por fase">
            {PHASES.map((ph) => (
              <span key={ph} title={`${PHASE_LABEL[ph]}: poder da lane com a build completa`}>
                <Glyph id={TOWER[ph]} size={11} /> <b>{Math.round(lane.poder[ph])}</b>
              </span>
            ))}
          </div>
        </div>
      )}

      <Timeline cat={cat} slot={slot} byId={byId} build={build} />

      <ItemList cat={cat} slot={slot} byId={byId} lst="starting" tier="initial" build={build}
        setPicker={setPicker} setSlot={setSlot} moveItem={moveItem} />
      <ItemList cat={cat} slot={slot} byId={byId} lst="items" tier="complete" build={build}
        setPicker={setPicker} setSlot={setSlot} moveItem={moveItem} />
    </section>
  );
}

function CardSlot({ cat, card, label, onPick }) {
  return card
    ? <Card size="s" cat={cat} card={card} onClick={onPick} />
    : <button type="button" className="slot-empty" onClick={onPick}>+ {label}</button>;
}

// Linha do tempo de build (bíblia §7): três marcos de loja; cada item no marco em que chega; "não chega" no fim.
function Timeline({ cat, slot, byId, build }) {
  if (!build) return <p className="small muted" style={{ margin: 0 }}>Escolha o herói para ver quando cada item chega.</p>;
  const all = [...build.starting.map((x, i) => ({ ...x, id: slot.starting[i] })), ...build.items.map((x, i) => ({ ...x, id: slot.items[i] }))];
  const at = (loja) => all.filter((x) => x.loja === loja);
  const late = [...at("não chega"), ...at("quebrado")];
  const name = (x) => cat.item[byId[x.id]?.card_id]?.name ?? x.item;
  return (
    <ol className="rail" aria-label="Linha do tempo de build" data-guide="decks.rail">
      {MILESTONES.map(([key, label, icon]) => (
        <li key={key}>
          <span className="mark"><Glyph id={icon} size={12} /> {label}</span>
          <span className="chips">
            {at(key).length ? at(key).map((x) => <span key={x.id} className="chip-item">{name(x)}</span>)
              : <span className="small muted">—</span>}
          </span>
        </li>
      ))}
      {late.length > 0 && (
        <li className="miss">
          <span className="mark"><Glyph id="alert" size={12} /> Não chega</span>
          <span className="chips">
            {late.map((x) => <span key={x.id} className="chip-item bad">{name(x)}{x.loja === "quebrado" ? " (quebrado)" : ""}</span>)}
          </span>
        </li>
      )}
    </ol>
  );
}

// Lista de itens na ordem de compra: arrastar para reordenar, ↑ ↓ pelo teclado, × tira.
function ItemList({ cat, slot, byId, lst, tier, build, setPicker, setSlot, moveItem }) {
  const pos = slot.position;
  const [drag, setDrag] = useState(null);
  const label = tier === "initial" ? "Itens iniciais" : "Itens completos";
  return (
    <div className="items">
      <span className="items-title">{label} <span className="muted">{slot[lst].length}/6</span></span>
      <ol className="ilist">
        {slot[lst].map((id, i) => {
          const c = byId[id];
          const def = c && cat.item[c.card_id];
          const fc = build?.[lst]?.[i];
          return (
            <li key={id} draggable className={drag === i ? "dragging" : ""}
              onDragStart={(e) => { setDrag(i); e.dataTransfer.effectAllowed = "move"; }}
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => { e.preventDefault(); if (drag !== null) moveItem(pos, lst, drag, i); setDrag(null); }}
              onDragEnd={() => setDrag(null)}>
              <span className="grip" aria-hidden="true">⋮⋮</span>
              <span className="grow" title={def ? `${def.name} · ${def.cost} de ouro` : ""}>{i + 1}. {def?.name ?? "?"}</span>
              {fc?.loja === "quebrado" && <Glyph id="gear-broken" size={14} label="quebrado: não entra" className="bad" />}
              {fc?.loja === "não chega" && <Glyph id="alert" size={14} label="não chega: falta ouro" className="bad" />}
              <button type="button" className="ghost" disabled={i === 0} aria-label={`Subir ${def?.name}`} onClick={() => moveItem(pos, lst, i, i - 1)}>↑</button>
              <button type="button" className="ghost" disabled={i === slot[lst].length - 1} aria-label={`Descer ${def?.name}`} onClick={() => moveItem(pos, lst, i, i + 1)}>↓</button>
              <button type="button" className="ghost" aria-label={`Tirar ${def?.name}`} onClick={() => setSlot(pos, { [lst]: slot[lst].filter((x) => x !== id) })}>×</button>
            </li>
          );
        })}
      </ol>
      {slot[lst].length < 6 && (
        <button type="button" className="ghost small add" onClick={() => setPicker({ kind: "item", position: pos, tier, title: `${label} · Pos ${pos}` })}>
          + {tier === "initial" ? "item inicial" : "item completo"}
        </button>
      )}
    </div>
  );
}
