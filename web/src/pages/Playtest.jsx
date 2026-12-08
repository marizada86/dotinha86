import { tint } from "../tint.jsx";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Card from "../Card.jsx";
import Lane from "../DeckLanes.jsx";
import { droppedText, pruneSales } from "../sales.js";
import { RARITIES, RARITY_LABEL, api } from "../api.js";
import { candidates, ITEM_QUEUES, placeCard, tacticText } from "../deck.js";
import { Glyph } from "../Icons.jsx";
import {
  catalogCards, durRange, fromSnapshot, missingOf, placeCopy, prune, retune, setAllRarity, toSnapshot,
} from "../sandbox.js";
import { CardPicker, EmptyState, Skeleton, Tabs } from "../ui.jsx";
import PlaytestMatch from "./PlaytestMatch.jsx";
import PlaytestTools from "./PlaytestTools.jsx";

// Modo playtester (PLAN-DOTA86-011, SPEC-DOTA86-012 PT3a): sandbox de decks com o catálogo inteiro.
// O editor é o mesmo de Decks (lanes, linha do tempo, seletor); a diferença é a fonte das cartas e os
// controles de raridade e nível em cada carta. Nada aqui cria carta nem mexe na economia (a API garante).
const MAX_DECKS = 30;
const RAR_SHORT = { common: "C", rare: "R", epic: "É", legendary: "L" };

const blank = (cat, name = "Novo deck") => fromSnapshot(cat, {
  v: 1, name, tactic: "balanced", team: null, team_rarity: "common", slots: [],
});
// Assinatura do rascunho para "alterações não salvas" (funciona com deck incompleto).
const sig = (deck, pool) => JSON.stringify([deck.name, deck.tactic, ...[deck.team_card, ...deck.slots.flatMap((s) => [s.pro, s.hero, ...ITEM_QUEUES.flatMap((queue) => ["|", ...s[queue]]), ...(s.sales?.length ? [`venda:${s.sales.join(";")}`] : []), "/"])]
  .map((id) => { const c = id && pool[id]; return c ? [c.kind, c.card_id, c.rarity, c.level ?? 0, c.durability ?? 0] : id; })]);
const slug = (s) => (s || "deck").toLowerCase().normalize("NFD").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

export default function Playtest({ ctx }) {
  const { cat, me, notify, confirm, setLeaveGuard } = ctx;
  const [list, setList] = useState(null);
  const [realDecks, setRealDecks] = useState([]);
  const [stages, setStages] = useState([]);
  const [cur, setCur] = useState(() => ({ id: null, ...blank(cat) }));      // { id, deck, pool }
  const [saved, setSaved] = useState(() => sig(cur.deck, cur.pool));
  const [preview, setPreview] = useState(null);
  const [error, setError] = useState("");
  const [picker, setPicker] = useState(null);
  const [newRarity, setNewRarity] = useState("common");
  const [newLevel, setNewLevel] = useState(1);
  const [importing, setImporting] = useState(false);
  const [view, setView] = useState("sandbox");       // "sandbox" | "partida"
  const { deck, pool } = cur;
  const dirty = sig(deck, pool) !== saved;

  const dirtyRef = useRef(false);
  dirtyRef.current = dirty;
  useEffect(() => { setLeaveGuard(() => dirtyRef.current); return () => setLeaveGuard(null); }, [setLeaveGuard]);

  const openDraft = (id, snap) => {
    const next = { id, ...fromSnapshot(cat, snap) };
    setCur(next);
    setSaved(id ? sig(next.deck, next.pool) : "");    // rascunho de atalho nasce "não salvo"
    setPreview(null);
  };
  const load = useCallback(async (selectId) => {
    const [ds, real, circ] = await Promise.all([api("playtest/decks"), api("decks"), api("pve/circuits")]);
    setList(ds);
    setRealDecks(real);
    setStages(circ.circuits.flatMap((c) => c.stages.map((s) => ({ ...s, circuit_name: c.name }))));
    const d = ds.find((x) => x.id === selectId) ?? (selectId === undefined ? ds[0] : null);
    if (d) openDraft(d.id, { ...d.deck, name: d.name });
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { if (me.playtester) load().catch((e) => setError(e.message)); }, [load, me.playtester]);

  const missing = missingOf(deck);
  const snap = useMemo(() => (missing.length ? null : toSnapshot(deck, pool)), [deck, pool, missing.length]);
  // prévia ao vivo pelo motor (só com deck completo: o retrato não aceita lane vazia)
  useEffect(() => {
    if (!snap) { setPreview(null); return undefined; }
    let alive = true;
    const h = setTimeout(() => {
      api("playtest/preview", { deck: snap })
        .then((pv) => { if (alive) { setPreview({ ...pv, of: snap }); setError(""); } })
        .catch((e) => { if (alive) { setPreview(null); setError(e.message); } });
    }, 250);
    return () => { alive = false; clearTimeout(h); };
  }, [snap]);

  const setDeck = (fn) => setCur((c) => ({ ...c, deck: typeof fn === "function" ? fn(c.deck) : fn }));
  useEffect(() => {                                        // vendas que deixaram de valer saem, com aviso
    if (!preview || preview.of !== snap) return;
    const cut = pruneSales(deck.slots, preview.sequencia);
    if (!cut) return;
    setDeck((d) => ({ ...d, slots: cut.slots }));
    notify(droppedText(cat, cut.dropped));
  }, [preview]); // eslint-disable-line react-hooks/exhaustive-deps
  const setSlot = (pos, patch) => setDeck((d) => ({ ...d, slots: d.slots.map((s) => (s.position === pos ? { ...s, ...patch } : s)) }));
  const moveItem = (pos, lst, from, to) => {
    const s = deck.slots.find((x) => x.position === pos);
    if (to < 0 || to >= s[lst].length || from === to) return;
    const arr = [...s[lst]];
    const [x] = arr.splice(from, 1);
    arr.splice(to, 0, x);
    setSlot(pos, { [lst]: arr });
  };
  const tune = (id, patch) => setCur((c) => ({ ...c, pool: { ...c.pool, [id]: retune(cat, c.pool[id], patch) } }));
  const allRarity = (r) => setCur((c) => ({ ...c, pool: setAllRarity(cat, c.pool, r) }));

  // seletor: candidatas = catálogo inteiro na raridade e no nível das "cartas novas"
  const catCards = useMemo(() => catalogCards(cat, newRarity, newLevel), [cat, newRarity, newLevel]);
  const allCards = useMemo(() => [...Object.values(pool), ...catCards], [pool, catCards]);
  const cands = useMemo(() => (picker ? candidates(cat, allCards, deck, picker, picker.keep) : []), [picker, allCards, cat, deck]);
  const reasons = useMemo(() => new Map(cands.map((x) => [x.card.id, x.reason])), [cands]);
  const pick = (card) => {
    const c = placeCopy(card);
    const next = placeCard(cat, deck, c, picker.position, undefined, picker.queue);
    if (next.error) setError(next.error);
    else setCur((cu) => ({ ...cu, deck: next.deck, pool: prune(next.deck, { ...cu.pool, [c.id]: c }) }));
  };

  const switchTo = async (next) => {
    if (dirty && !(await confirm({ title: "Trocar de deck sem salvar?", confirmLabel: "Descartar alterações", danger: true,
      body: <p>As alterações em <b>{deck.name}</b> ainda não foram salvas e vão se perder.</p> }))) return false;
    if (next === "new") { const b = { id: null, ...blank(cat) }; setCur(b); setSaved(sig(b.deck, b.pool)); setPreview(null); }
    else { const d = list.find((x) => x.id === next); openDraft(d.id, { ...d.deck, name: d.name }); }
    return true;
  };

  const save = async () => {
    setError("");
    try {
      const body = { name: deck.name, deck: snap };
      const d = cur.id ? await api(`playtest/decks/${cur.id}`, body, "PUT") : await api("playtest/decks", body);
      notify("Deck do sandbox salvo");
      await load(d.id);
    } catch (e) { setError(e.message); }
  };
  const remove = async () => {
    if (!(await confirm({ title: "Apagar este deck do sandbox?", confirmLabel: "Apagar", danger: true,
      body: <p><b>{deck.name}</b> sai do sandbox. Nenhuma carta real é afetada.</p> }))) return;
    try {
      await api(`playtest/decks/${cur.id}`, {}, "DELETE");
      notify("Deck do sandbox apagado");
      setSaved(sig(deck, pool));                        // não pergunta de novo ao trocar
      const b = { id: null, ...blank(cat) };
      setCur(b); setSaved(sig(b.deck, b.pool));
      await load(null);
    } catch (e) { setError(e.message); }
  };

  // atalhos (PLAN-011 §2): o resultado abre como rascunho novo; salvar é outro passo
  const fromSource = async (body, name) => {
    setError("");
    if (dirty && !(await confirm({ title: "Descartar o rascunho atual?", confirmLabel: "Descartar", danger: true,
      body: <p>As alterações em <b>{deck.name}</b> não foram salvas e vão se perder.</p> }))) return;
    try {
      const { deck: s } = await api("playtest/source", body);
      openDraft(null, { ...s, name });
      notify(`${name}: confira e salve`);
    } catch (e) { setError(e.message); }
  };
  const exportJson = async (download) => {
    const text = JSON.stringify(snap, null, 2);
    if (download) {
      const a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([text], { type: "application/json" }));
      a.download = `sandbox-${slug(deck.name)}.json`;
      a.click();
      URL.revokeObjectURL(a.href);
      return;
    }
    try { await navigator.clipboard.writeText(text); notify("JSON do deck copiado"); }
    catch { setError("Não deu para copiar: use Baixar JSON."); }
  };

  if (!me.playtester) {
    return <div className="grid"><h1>Modo playtester</h1>
      <div className="panel"><EmptyState icon="alert" text="O modo playtester não está liberado para esta conta." /></div></div>;
  }
  if (!list) return <div className="grid"><h1>Modo playtester</h1>{error ? <div className="error" role="alert">{error}</div> : <Skeleton cards={5} />}</div>;

  // controles de cada carta; na lista de itens (`where === "item"`) o seletor é compacto, só com a letra
  const tools = (id, where) => {
    const c = pool[id];
    if (!c) return null;
    const short = where === "item";
    return (
      <span className="pt-tune">
        <select className={`mini rar-${c.rarity}`} value={c.rarity} aria-label={`Raridade de ${cat[c.kind]?.[c.card_id]?.name ?? c.card_id}`}
          title={RARITY_LABEL[c.rarity]} onChange={(e) => tune(id, { rarity: e.target.value })}>
          {RARITIES.map((r) => <option key={r} value={r}>{short ? RAR_SHORT[r] : `${RAR_SHORT[r]} · ${RARITY_LABEL[r]}`}</option>)}
        </select>
        {c.kind === "pro" && (
          <label className="small">nv <input className="mini" type="number" min={1} max={cat.rules.max_level} value={c.level}
            aria-label={`Nível de ${cat.pro[c.card_id]?.name ?? c.card_id}`} onChange={(e) => tune(id, { level: Number(e.target.value) || 1 })} /></label>
        )}
        {c.kind === "item" && (() => {
          const [lo, hi] = durRange(cat, c.rarity);
          return (
            <select className="mini" value={c.durability_max} title={`Durabilidade máxima (${RARITY_LABEL[c.rarity]}: ${lo}–${hi})`}
              aria-label={`Durabilidade máxima de ${cat.item[c.card_id]?.name ?? c.card_id}`}
              onChange={(e) => tune(id, { durabilityMax: Number(e.target.value) })}>
              {Array.from({ length: hi - lo + 1 }, (_, k) => lo + k).map((v) => <option key={v} value={v}>{short ? `${v}` : `máx ${v}`}</option>)}
            </select>
          );
        })()}
      </span>
    );
  };
  const power = preview?.poder_efetivo ?? null;
  const team = deck.team_card && pool[deck.team_card];

  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h1 style={{ margin: 0 }}>Modo playtester</h1>
        {view === "sandbox" && (
          <button type="button" disabled={list.length >= MAX_DECKS} title={list.length >= MAX_DECKS ? `Limite de ${MAX_DECKS} decks no sandbox` : ""}
            onClick={() => switchTo("new")}>+ Novo deck</button>
        )}
      </div>
      <Tabs label="Modo playtester" value={view} onChange={setView}
        tabs={[{ id: "sandbox", label: "Sandbox" }, { id: "partida", label: "Partida de teste" }, { id: "ferramentas", label: "Ferramentas" }]} />
      <div hidden={view !== "partida"}><PlaytestMatch ctx={ctx} active={view === "partida"} prefer={cur.id} /></div>
      <div hidden={view !== "ferramentas"}><PlaytestTools ctx={ctx} active={view === "ferramentas"} /></div>
      <div className="grid" hidden={view !== "sandbox"}>
      <p className="muted" style={{ margin: 0 }}>
        Sandbox: qualquer carta do catálogo, em qualquer raridade e nível, com as mesmas regras de montagem do jogo.
        Nada daqui vira carta nem muda sua conta. {list.length}/{MAX_DECKS} decks.
      </p>
      {list.length > 0 && (
        <Tabs label="Decks do sandbox" value={cur.id ?? "new"} onChange={switchTo}
          tabs={[...list.map((d) => ({ id: d.id, label: d.name })), ...(cur.id ? [] : [{ id: "new", label: deck.name || "Novo deck" }])]} />
      )}
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}

      <section className="panel deck-head" aria-label="Deck do sandbox">
        <label className="field">
          <span>Nome</span>
          <input value={deck.name} maxLength={60} onChange={(e) => setDeck({ ...deck, name: e.target.value })} />
        </label>
        <label className="field">
          <span>Tática</span>
          <select value={deck.tactic} onChange={(e) => setDeck({ ...deck, tactic: e.target.value })}>
            {Object.entries(cat.tactics).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
          </select>
          <small className="muted">{tint(tacticText(cat.rules, deck.tactic))}</small>
        </label>
        <div className="field">
          <span>Carta de time</span>
          {team ? (
            <div className="team-pick">
              <Card size="s" cat={cat} card={team} onClick={() => setPicker({ kind: "team", keep: deck.team_card, title: "Carta de time" })} />
              {tools(deck.team_card)}
              <button type="button" className="ghost small" onClick={() => setCur((c) => { const nd = { ...c.deck, team_card: null }; return { ...c, deck: nd, pool: prune(nd, c.pool) }; })}>tirar</button>
            </div>
          ) : (
            <button type="button" onClick={() => setPicker({ kind: "team", title: "Carta de time" })}>Escolher carta de time</button>
          )}
        </div>
        <div className="deck-actions">
          <span className="power" title="Soma do poder das 5 lanes nas 3 fases, com a build completa">
            Poder <b>{power != null ? power.toLocaleString("pt-BR") : "—"}</b>
          </span>
          {dirty && <span className="tag warn">alterações não salvas</span>}
          {cur.id && <button type="button" className="ghost danger" onClick={remove}>Apagar</button>}
          <button type="button" className="primary" disabled={missing.length > 0 || !dirty} onClick={save}
            title={missing.length ? `Falta: ${missing.join(", ")}` : dirty ? "" : "Nada para salvar"}>Salvar</button>
        </div>
      </section>

      <section className="panel pt-tools" aria-label="Cartas e atalhos">
        <div className="field">
          <span>Cartas novas</span>
          <div className="row">
            <select value={newRarity} aria-label="Raridade das cartas novas" onChange={(e) => setNewRarity(e.target.value)}>
              {RARITIES.map((r) => <option key={r} value={r}>{RARITY_LABEL[r]}</option>)}
            </select>
            <label className="small">pro nv <input className="mini" type="number" min={1} max={cat.rules.max_level} value={newLevel}
              aria-label="Nível dos pro-players novos" onChange={(e) => setNewLevel(Math.max(1, Math.min(cat.rules.max_level, Number(e.target.value) || 1)))} /></label>
          </div>
        </div>
        <div className="field">
          <span>Todo o deck</span>
          <div className="row">
            <button type="button" onClick={() => allRarity("common")}>Tudo Comum</button>
            <button type="button" onClick={() => allRarity("legendary")}>Tudo Lendário</button>
          </div>
        </div>
        <div className="field">
          <span>Começar de</span>
          <div className="row">
            <select aria-label="Copiar deck real" value="" disabled={!realDecks.length}
              onChange={(e) => { const d = realDecks.find((x) => x.id === Number(e.target.value)); if (d) fromSource({ from: "deck", id: d.id }, `Cópia de ${d.name}`); }}>
              <option value="">{realDecks.length ? "Copiar deck real…" : "Sem deck real"}</option>
              {realDecks.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
            </select>
            <select aria-label="Copiar bot de uma etapa" value=""
              onChange={(e) => { const n = Number(e.target.value); if (n) fromSource({ from: "bot", stage: n }, `Bot da etapa ${n}`); }}>
              <option value="">Copiar bot…</option>
              {stages.map((s) => <option key={s.stage} value={s.stage}>Etapa {s.stage} · {s.circuit_name} {s.index}/{s.of}</option>)}
            </select>
            <button type="button" title={`O motor monta o time com o catálogo inteiro em ${RARITY_LABEL[newRarity]} e a tática escolhida`}
              onClick={() => fromSource({ from: "engine", rarity: newRarity, tactic: deck.tactic }, `Motor · ${RARITY_LABEL[newRarity]}`)}>Preencher pelo motor</button>
          </div>
        </div>
        <div className="field">
          <span>JSON</span>
          <div className="row">
            <button type="button" disabled={!snap} title={snap ? "" : "Complete o deck para exportar"} onClick={() => exportJson(false)}>Copiar JSON</button>
            <button type="button" disabled={!snap} onClick={() => exportJson(true)}>Baixar JSON</button>
            <button type="button" onClick={() => setImporting(true)}>Importar</button>
          </div>
        </div>
      </section>

      {missing.length > 0 && <p className="small muted" style={{ margin: 0 }}>Para salvar e ver a prévia, falta: {missing.join(", ")}.</p>}
      <div className="lanes">
        {deck.slots.map((s) => (
          <Lane key={s.position} cat={cat} slot={s} byId={pool} build={preview?.build?.[s.position]} tools={tools}
            lane={preview?.lanes?.[s.position]} setPicker={setPicker} moveItem={moveItem}
            sequence={preview?.sequencia?.[s.position]} updating={preview?.of !== snap}
            setSlot={(pos, patch) => setCur((c) => {
              const nd = { ...c.deck, slots: c.deck.slots.map((x) => (x.position === pos ? { ...x, ...patch } : x)) };
              return { ...c, deck: nd, pool: prune(nd, c.pool) };
            })} />
        ))}
      </div>

      <CardPicker open={!!picker} onClose={() => setPicker(null)} cat={cat} title={picker?.title ? `${picker.title} · ${RARITY_LABEL[newRarity]}` : ""}
        cards={cands.map((x) => x.card)} reason={(c) => reasons.get(c.id)} onPick={pick} />
      </div>
      <ImportDialog open={importing} onClose={() => setImporting(false)}
        onImport={async (data) => {
          if (dirty && !(await confirm({ title: "Descartar o rascunho atual?", confirmLabel: "Descartar", danger: true,
            body: <p>As alterações em <b>{deck.name}</b> não foram salvas e vão se perder.</p> }))) return;
          openDraft(null, { ...data, name: data.name || "Importado" });
          notify("Deck importado: confira e salve");
        }} />
    </div>
  );
}

// Importar = colar o JSON exportado (o servidor valida de novo ao salvar).
function ImportDialog({ open, onClose, onImport }) {
  const ref = useRef(null);
  const [text, setText] = useState("");
  const [err, setErr] = useState("");
  useEffect(() => {
    const d = ref.current;
    if (open && !d.open) { setText(""); setErr(""); d.showModal(); }
    if (!open && d.open) d.close();
  }, [open]);
  const go = () => {
    let data;
    try { data = JSON.parse(text); } catch { setErr("Isso não é um JSON válido."); return; }
    if (data?.v !== 1 || !Array.isArray(data.slots)) { setErr("Não é um deck exportado do sandbox (versão 1)."); return; }
    onClose();
    onImport(data);
  };
  return (
    <dialog ref={ref} className="modal" aria-labelledby="pt-import-t" onCancel={(e) => { e.preventDefault(); onClose(); }}>
      <h2 id="pt-import-t">Importar deck</h2>
      <p className="small muted">Cole o JSON copiado com "Copiar JSON" (o seu ou o de outro playtester).</p>
      <textarea className="pt-json" rows={10} value={text} aria-label="JSON do deck" onChange={(e) => setText(e.target.value)} />
      {err && <p className="bad small" role="alert">{err}</p>}
      <div className="modal-actions">
        <button type="button" className="ghost" onClick={onClose}>Cancelar</button>
        <button type="button" className="primary" disabled={!text.trim()} onClick={go}>Importar</button>
      </div>
    </dialog>
  );
}
