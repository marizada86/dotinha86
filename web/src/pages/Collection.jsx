import { useEffect, useId, useLayoutEffect, useMemo, useRef, useState } from "react";
import Card from "../Card.jsx";
import CombatView from "../CombatView.jsx";
import "../combat-view.css";
import { RARITIES, RARITY_LABEL, api } from "../api.js";
import { KINDS, buildAlbum, cardPower, combos, duplicates, fusePairsOfStack, loadSeen, lockReason, markSeen, matches, progress } from "../album.js";
import { ATTR_LABEL } from "../cardStats.js";
import { brokenDeadline } from "../brokenItem.js";
import { Glyph } from "../Icons.jsx";
import { EmptyState, Skeleton, Tabs, closeOnBackdrop } from "../ui.jsx";
import { OWN } from "../ownArt.js";
import HelpLink from "../guide/HelpLink.jsx";
import { cardRate, pts } from "../sponsorship.js";
import { confirmXpLoss } from "./workshop/XpLoss.jsx";
import { HoldButton, QuickRepair, useQuick } from "../quick.jsx";

// Coleção como álbum (PLAN-DOTA86-008 §2.3, SPEC-DOTA86-009 fase 4): pilhas por carta e raridade, cartas não
// descobertas em silhueta, progresso, abas e chips, detalhe da carta (C4 do PLAN-009) e modo desmontar explícito.
const TAB_LABEL = { all: "Todas as cartas", hero: "Heróis", pro: "Pros", item: "Itens", team: "Times" };
const SORTS = {
  power: ["Raridade e poder", (cat) => (a, b) =>
    RARITIES.indexOf(b.rarity) - RARITIES.indexOf(a.rarity) || KINDS.indexOf(a.kind) - KINDS.indexOf(b.kind) ||
    cardPower(cat, b) - cardPower(cat, a)],
  name: ["Nome", () => () => 0],
  recent: ["Mais recentes", () => (a, b) => b.id - a.id],
  fuse: ["Dá para fundir primeiro", (cat) => SORTS.power[1](cat)],   // PLAN-019 S-001: a ordem extra vem de `pairsOf` em `tiles`
};
const STATES = [["owned", "Tenho"], ["missing", "Faltam"], ["deck", "No deck"], ["worn", "Desgastadas"],
  ["fuse", "Dá para fundir"], ["dups", "Repetidos"], ["locked", "Travadas"]];

function Chips({ label, options, value, onChange }) {
  return (
    <div className="chips" role="group" aria-label={label}>
      {options.map(([v, l]) => (
        <button key={v} type="button" className={`chip ${value === v ? "on" : ""}`} aria-pressed={value === v}
          onClick={() => onChange(value === v ? null : v)}>{l}</button>
      ))}
    </div>
  );
}

export default function Collection({ ctx }) {
  const { cat, me, refresh, notify, confirm } = ctx;
  const [cards, setCards] = useState(null);       // null = carregando
  const [found, setFound] = useState(new Set());  // itens descobertos (registro permanente da Forja)
  // Dois modos (SPEC-DOTA86-039): Colecionador (padrão, abre nas coleções) e Combate. A escolha fica no aparelho.
  const modeKey = `dota86.colmode.${me.player}`;
  const [view, setView] = useState(() => (localStorage.getItem(modeKey) === "combat" && !ctx.touring ? "combat" : "collector"));
  const chooseView = (v) => { localStorage.setItem(modeKey, v); setView(v); };
  // "#/colecao?sets" abre em Coleções; no tutorial abre no álbum, onde ficam as marcas do Guia
  const [tab, setTab] = useState(() => (ctx.touring && window.location.hash.split("?")[1] !== "sets" ? "all" : "sets"));
  useEffect(() => { if (ctx.touring) { setView("collector"); } }, [ctx.touring]);
  const [f, setF] = useState({ rarity: null, attr: null, pos: null, state: null, q: "" });
  const [sort, setSort] = useState("power");
  const [showFilters, setShowFilters] = useState(false);   // chips escondidos atrás do botão Filtros (pedido do dono)
  const [onlyMine, setOnlyMine] = useState(true);   // U4: por padrão só as cartas que o jogador tem (as que faltam ficam no filtro "Faltam")
  const [mode, setMode] = useState("album");      // "album" | "dismantle"
  const [sel, setSel] = useState(new Set());
  const [detail, setDetail] = useState(null);     // `${kind}:${card_id}`
  const detailTrigger = useRef(null);
  const [seen, setSeen] = useState(null);
  const [error, setError] = useState("");
  // Monitor de cartas (SPEC-DOTA86-029): começa desligado; a escolha fica no aparelho
  const marksKey = `dota86.marks.${me.player}`;
  const hasMarks = !!me.perks?.includes("card_marks");
  const [marksOn, setMarksOn] = useState(() => localStorage.getItem(marksKey) === "1");
  const marksOf = (s) => (hasMarks && marksOn ? [
    s.copies.some((c) => c.kind === "item" && !c.forged && c.durability < c.durability_max) && "desgastada",
    fusePairsOfStack(s) > 0 && "funde",
    s.copies.some((c) => c.id !== s.rep.id && !c.in_deck && !c.in_defense && !c.forged && !c.locked) && "repetida",
  ].filter(Boolean) : undefined);
  const [sets, setSets] = useState(null);         // coleções completas (PLAN-DOTA86-019 B-003); GET /api/collections

  const load = async () => {
    const [cs, forge, st] = await Promise.all([api("collection"), api("combat/forge"), api("collections")]);
    setCards(cs);
    setSets(st);
    setFound(new Set(forge.items.filter((i) => i.discovered).map((i) => i.item_id)));
    setSeen((s) => s ?? loadSeen(me.player, cs));
  };
  useEffect(() => { load().catch((e) => setError(e.message)); }, []);

  const album = useMemo(() => (cards ? buildAlbum(cat, cards, found) : []), [cat, cards, found]);
  const entriesByKey = useMemo(() => new Map(album.map((e) => [`${e.kind}:${e.card_id}`, e])), [album]);
  const prog = useMemo(() => progress(album), [album]);
  const setFilter = (patch) => setF((x) => ({ ...x, ...patch }));

  const tiles = useMemo(() => {
    const entries = album.filter((e) => (tab === "all" || e.kind === tab) && matches(cat, e, f)
      && (!onlyMine || f.state === "missing" || e.stacks.length > 0));
    const owned = entries.flatMap((e) => e.stacks.map((s) => ({ e, s, card: s.rep })));
    const cmp = SORTS[sort][1](cat);
    const pairsOf = (t) => (sort === "fuse" ? fusePairsOfStack(t.s) : 0);
    owned.sort((a, b) => pairsOf(b) - pairsOf(a) || cmp(a.card, b.card) || a.e.def.name.localeCompare(b.e.def.name));
    const rest = entries.filter((e) => !e.stacks.length).sort((a, b) => a.def.name.localeCompare(b.def.name)).map((e) => ({ e, s: null }));
    return [...owned, ...rest];
  }, [album, tab, f, sort, cat, onlyMine]);

  // ---- modo desmontar
  const copies = useMemo(() => tiles.flatMap((t) => (t.s ? t.s.copies.map((c) => ({ t, c })) : [])), [tiles]);
  const byId = useMemo(() => Object.fromEntries((cards ?? []).map((c) => [c.id, c])), [cards]);
  const gain = [...sel].reduce((n, id) => n + (byId[id] ? me.prices.dismantle[byId[id].rarity] : 0), 0);
  const toggle = (c) => {
    if (lockReason(c)) return;
    setSel((s) => { const n = new Set(s); n.has(c.id) ? n.delete(c.id) : n.add(c.id); return n; });
  };
  const leaving = useMemo(() => album.filter((e) => e.kind !== "item" && e.stacks.length &&
    e.stacks.every((s) => s.copies.every((c) => sel.has(c.id)))).map((e) => e.def.name), [album, sel]);

  const dismantle = async () => {
    // sem janela só para Comuns que deixam pelo menos outra cópia (que não seja da Forja)
    const onlySpare = [...sel].every((id) => byId[id]?.rarity === "common"
      && cards.some((c) => c.kind === byId[id].kind && c.card_id === byId[id].card_id && !c.forged && !sel.has(c.id)));
    const ok = await confirm({
      sure: onlySpare ? "desmontar" : null, title: "Desmontar cartas", confirmLabel: `Desmontar ${sel.size}`, danger: true, irreversible: true,
      body: (
        <>
          <p>{sel.size} {sel.size === 1 ? "carta" : "cartas"} → <b>+{gain} Fragmentos</b></p>
          {leaving.length > 0 && <p className="small bad">Última cópia, sai do álbum: {leaving.join(", ")}.</p>}
        </>
      ),
    });
    if (!ok) return;
    try {
      await api("combat/dismantle", { cards: [...sel] });
      notify(`+${gain} Fragmentos`);
      setSel(new Set());
      setMode("album");
      await load();
      await refresh();
    } catch (e) { setError(e.message); }
  };

  // ---- detalhe
  const openDetail = (e, trigger) => {
    detailTrigger.current = trigger;
    setDetail(`${e.kind}:${e.card_id}`);
    const ids = e.stacks.flatMap((s) => s.copies.map((c) => c.id));
    if (ids.some((id) => !seen?.has(id))) setSeen((s) => markSeen(me.player, s, ids));
  };
  const detailEntry = detail && entriesByKey.get(detail);

  // Trava de segurança (PLAN-019 S-003): barra desmontar, fundir e queimar; não tira a carta do deck.
  const lock = async (ids, locked) => {
    try {
      await api("cards/lock", { cards: ids, locked });
      notify(locked ? (ids.length === 1 ? "Carta travada" : `${ids.length} cartas travadas`) : (ids.length === 1 ? "Carta destravada" : `${ids.length} cartas destravadas`));
      await load();
    } catch (e) { setError(e.message); }
  };

  if (!cards) return <div className="grid"><h1>Coleção</h1>{error ? <div className="error">{error}</div> : <Skeleton cards={12} />}</div>;

  const isNew = (s) => seen && s.copies.some((c) => !seen.has(c.id));
  const showAttr = tab === "all" || tab === "hero" || tab === "item";
  const showPos = tab === "all" || tab === "hero" || tab === "pro";
  const pct = Math.round((100 * prog.all.found) / prog.all.total);
  const active = ["rarity", "attr", "pos", "state"].filter((k) => f[k] != null).length;   // filtros ligados (sem a busca)
  const emptyCollection = prog.all.found === 0 && cards.length === 0;

  return (
    <div className={`grid ${mode === "dismantle" ? "with-bar" : ""}`}>
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div className="row page-head"><h1 style={{ margin: 0 }}>Coleção</h1><HelpLink ctx={ctx} place="colecao" /></div>
        <div className="album-prog" title="Cartas descobertas no álbum" data-guide="colecao.progress">
          <span><b>{prog.all.found}</b>/{prog.all.total} descobertas</span>
          <div className="bar"><i style={{ width: `${pct}%` }} /></div>
        </div>
      </div>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      {ctx.me.starter?.left > 0 && (
        <div className="panel row" data-guide="colecao.starter" style={{ justifyContent: "space-between" }}>
          <span><Glyph id="chest" size={16} /> Você tem <b>{ctx.me.starter.left}</b> {ctx.me.starter.left === 1 ? "baú" : "baús"} do pacote inicial para abrir.</span>
          <button type="button" className="primary" onClick={() => ctx.go("loja")}>Abrir na Loja</button>
        </div>
      )}

      <div className="chips col-mode" role="group" aria-label="Modo da Coleção">
        {[["collector", "Colecionador"], ["combat", "Combate"]].map(([v, l]) => (
          <button key={v} type="button" className={`chip ${view === v ? "on" : ""}`} aria-pressed={view === v} onClick={() => chooseView(v)}>{l}</button>
        ))}
      </div>

      {view === "combat" && <CombatView ctx={ctx} />}

      {view === "collector" && (<>
      <div className="collection-types">
      <Tabs label="Tipo de carta" guide="colecao.tabs" value={tab} onChange={(v) => { setTab(v); setFilter({ attr: null, pos: null }); }}
        tabs={[{ id: "sets", label: "Coleções", count: `${sets.sets.filter((s) => s.complete).length}/${sets.sets.length}` },
          ...["all", ...KINDS].map((k) => ({ id: k, label: TAB_LABEL[k], count: `${prog[k].found}/${prog[k].total}` }))]} />
      </div>

      {emptyCollection && tab === "sets" && (
        <div className="panel"><EmptyState icon="chest" art={OWN.journey.display}
          text="Sua coleção começa com as cartas dos primeiros baús."
          action={me.starter?.left > 0 ? undefined : { label: "Ver baús na Loja", onClick: () => ctx.go("loja") }} /></div>
      )}
      {tab === "sets" && <SetsPanel ctx={ctx} data={sets} entriesByKey={entriesByKey} openDetail={openDetail}
        reload={async () => { await load(); await refresh(); }} setError={setError} />}

      {tab !== "sets" && (<>
      <section className="panel filters" aria-label="Filtros">
        <div className="row filters-bar">
          <input type="search" placeholder="buscar pelo nome" value={f.q} onChange={(e) => setFilter({ q: e.target.value })} aria-label="Buscar carta" />
          <button type="button" className={`chip ${onlyMine ? "on" : ""}`} aria-pressed={onlyMine} data-guide="colecao.only-mine"
            title="Esconde as cartas que você ainda não tem; o filtro Faltam mostra só elas" onClick={() => setOnlyMine((v) => !v)}>Só as que tenho</button>
          <button type="button" data-guide="colecao.filters" className={`filters-toggle ${active ? "on" : ""}`} aria-expanded={showFilters} aria-controls="colecao-filtros"
            onClick={() => setShowFilters((v) => !v)}>
            <Glyph id={showFilters ? "close" : "menu"} size={14} /> Filtros{active ? <span className="tag warn">{active}</span> : null}
          </button>
          {active > 0 && <button type="button" className="ghost small" onClick={() => setFilter({ rarity: null, attr: null, pos: null, state: null })}>Limpar</button>}
          <span className="spacer" />
          <select value={sort} onChange={(e) => setSort(e.target.value)} aria-label="Ordem">
            {Object.entries(SORTS).map(([k, [l]]) => <option key={k} value={k}>Ordem: {l}</option>)}
          </select>
          {hasMarks && (
            <button type="button" className={`chip ${marksOn ? "on" : ""}`} aria-pressed={marksOn}
              onClick={() => { localStorage.setItem(marksKey, marksOn ? "0" : "1"); setMarksOn(!marksOn); }}>Selos</button>
          )}
          {mode === "album"
            ? <button type="button" className="ghost" onClick={() => setMode("dismantle")} title="Selecionar cartas para desmontar em Fragmentos">Selecionar cartas</button>
            : <button type="button" onClick={() => { setMode("album"); setSel(new Set()); }}>Sair da seleção</button>}
        </div>
        {showFilters && (
          <div id="colecao-filtros" className="filters-body">
            <Chips label="Raridade" value={f.rarity} onChange={(v) => setFilter({ rarity: v })} options={RARITIES.map((r) => [r, RARITY_LABEL[r]])} />
            {showAttr && <Chips label="Atributo" value={f.attr} onChange={(v) => setFilter({ attr: v })} options={["str", "agi", "int", "uni"].map((a) => [a, ATTR_LABEL[a]])} />}
            {showPos && <Chips label="Posição" value={f.pos} onChange={(v) => setFilter({ pos: v })} options={[1, 2, 3, 4, 5].map((p) => [p, `Pos ${p}`])} />}
            <Chips label="Estado" value={f.state} onChange={(v) => setFilter({ state: v })} options={STATES} />
          </div>
        )}
      </section>

      {mode === "dismantle" && (
        <p className="small muted" style={{ margin: 0 }}>
          Modo seleção: clique nas cópias para selecionar e desmonte na barra de baixo. Cartas em deck e cópias da Forja não se desmontam.{" "}
          <button type="button" className="ghost small" disabled={!me.perks?.includes("triage")} onClick={() => setSel(new Set(duplicates([...new Set(tiles.map((t) => t.e))])))}>Selecionar as repetidas visíveis</button>
          {!me.perks?.includes("triage") && <>{" "}Pede a Melhoria Triagem. <a href="#/combate?bancada">Ver na Bancada</a></>}
        </p>
      )}

      <div className="cards" data-guide="colecao.cards">
        {mode === "album" && tiles.map(({ e, s }) => (
          <AlbumCard key={s?.key ?? `${e.kind}:${e.card_id}`} cat={cat} entry={e} stack={s}
            marks={s && marksOf(s)} isNew={s && isNew(s)} openDetail={openDetail} />
        ))}
        {mode === "dismantle" && copies.map(({ c }) => (
          <Card key={c.id} cat={cat} card={c} selected={sel.has(c.id)} blocked={lockReason(c)} onClick={() => toggle(c)} />
        ))}
      </div>
      {!(mode === "dismantle" ? copies.length : tiles.length) && (
        <p className="muted">
          {emptyCollection && !f.q && !active ? "Você ainda não recebeu cartas. " : onlyMine ? "Nenhuma carta sua com esse filtro. " : "Nenhuma carta com esse filtro. "}
          {onlyMine && <button type="button" className="ghost small" onClick={() => setOnlyMine(false)}>Mostrar também as que faltam</button>}
        </p>
      )}

      {mode === "dismantle" && (
        <div className="action-bar" role="region" aria-label="Desmontar">
          <span><b>{sel.size}</b> {sel.size === 1 ? "carta" : "cartas"} → <b className="frag">+{gain} Fragmentos</b></span>
          <span className="spacer" />
          {sel.size > 0 && <button type="button" className="ghost" onClick={() => setSel(new Set())}>Limpar</button>}
          <button type="button" className="danger" disabled={!sel.size} onClick={dismantle}>Desmontar {sel.size || ""}</button>
        </div>
      )}
      </>)}
      </>)}

      <Detail ctx={ctx} reload={load} cat={cat} entry={detailEntry} cards={cards} trigger={detailTrigger}
        onClose={() => setDetail(null)} go={ctx.go} onLock={lock} />
    </div>
  );
}

function AlbumCard({ cat, entry, stack, marks, isNew, openDetail }) {
  const onClick = (event) => openDetail(entry, event.currentTarget);
  if (stack) {
    return <Card cat={cat} card={stack.rep} count={stack.copies.length} marks={marks} isNew={isNew} onClick={onClick} />;
  }
  return <Card cat={cat} card={{ kind: entry.kind, card_id: entry.card_id, rarity: "common" }}
    undiscovered={!entry.discovered} noCopy={entry.discovered} onClick={onClick} />;
}

// Coleções completas (PLAN-DOTA86-019 B-003): conjuntos do álbum (time, edição, posição, atributo, loja) com progresso,
// faltantes e o prêmio único, que se resgata à mão. A conquista de cada grupo só dá título (Conquistas).
function SetsPanel({ ctx, data, entriesByKey, openDetail, reload, setError }) {
  const { cat, notify } = ctx;
  const [group, setGroup] = useState(null);
  const [busy, setBusy] = useState(false);
  const [expanded, setExpanded] = useState(new Set());
  const list = data.sets.filter((s) => !group || s.group === group);
  const done = data.sets.filter((s) => s.complete).length;
  const claim = async (s) => {
    setBusy(true);
    setError("");
    try {
      const r = await api("collections/claim", { set: s.id });
      notify(`${s.label}: +${r.points} Pontos e +${r.fragments} Fragmentos`);
      await reload();
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  };
  return (
    <section className="grid" aria-label="Coleções completas" data-guide="colecao.sets">
      <p className="small muted" style={{ margin: 0 }}>
        Complete um conjunto com <b>uma carta de cada membro</b> (qualquer raridade; itens contam depois de descobertos) e resgate o
        prêmio, que vale <b>uma vez</b>. <b>{done}</b> de {data.sets.length} completas · valor da coleção <b>{data.value}</b> pontos.
      </p>
      <Chips label="Grupo" value={group} onChange={setGroup} options={data.groups.map((g) => [g.id, g.label])} />
      {list.map((s) => {
        const pct = Math.round((100 * s.have) / s.size);
        const open = expanded.has(s.id);
        return (
          <details className="panel collection-set" key={s.id} open={open} onToggle={(event) => {
            const isOpen = event.currentTarget.open;
            setExpanded((previous) => {
              if (previous.has(s.id) === isOpen) return previous;
              const next = new Set(previous);
              if (isOpen) next.add(s.id);
              else next.delete(s.id);
              return next;
            });
          }}>
            <summary className="collection-set-summary">
              <strong>{s.label}</strong>
              <span className="small">{s.have} de {s.size}</span>
              <span className="collection-set-arrow" aria-hidden="true" />
              <span className="bar" aria-hidden="true"><i style={{ width: `${pct}%` }} /></span>
              {s.claimed ? <span className="tag ok">Resgatada</span> : s.complete ? <span className="tag warn">Completa</span> : null}
            </summary>
            {open && (
              <div className="grid collection-set-body">
                <div className="row" style={{ justifyContent: "space-between" }}>
                  <span className="small muted">Prêmio único de {s.reward.points} Pontos e {s.reward.fragments} Fragmentos</span>
                  {s.complete && !s.claimed && data.enabled && (
                    <button type="button" className="primary" disabled={busy} onClick={() => claim(s)}>Resgatar</button>
                  )}
                </div>
                <ul className="cards collection-set-cards" aria-label={`Cartas de ${s.label}`}>
                  {s.members.map((member) => {
                    const key = `${member.kind}:${member.id}`;
                    const entry = entriesByKey.get(key);
                    if (!entry) return null;
                    return <li key={key}><AlbumCard cat={cat} entry={entry} stack={entry.stacks[0]} openDetail={openDetail} /></li>;
                  })}
                </ul>
              </div>
            )}
          </details>
        );
      })}
    </section>
  );
}

// Detalhe da carta (bíblia §6.3 tamanho L; PLAN-009 C4): todas as cópias, combinações e atalhos.
function Detail({ ctx, reload, cat, entry, cards, trigger, onClose, go, onLock }) {
  const ref = useRef(null);
  const titleId = useId();
  const run = useQuick(ctx, reload);
  const has = (id) => !!ctx.me.perks?.includes(id);
  const [rarity, setRarity] = useState(null);
  useLayoutEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (entry && !d.open) { d.showModal(); setRarity(null); }
    if (!entry && d.open) {
      d.close();
      trigger.current?.focus({ preventScroll: true });
      trigger.current = null;
    }
  }, [entry, trigger]);
  const owned = useMemo(() => new Set(cards.map((c) => `${c.kind}:${c.card_id}`)), [cards]);
  const stack = entry && (entry.stacks.find((s) => s.rarity === rarity) ?? entry.stacks[0]);
  const list = entry ? combos(cat, entry, owned) : [];
  // Quick (SPEC-DOTA86-028): par livre da pilha e repetidas que dá para vender
  const free = (c) => !c.in_deck && !c.in_defense && !c.locked && !c.forged;
  const pair = stack && stack.rarity !== "legendary" ? stack.copies.filter(free).slice(0, 2) : [];
  const sellable = (c) => free(c) && entry.stacks.some((s) => s.copies.some((o) => o.id !== c.id && !o.forged));
  const action = entry && {
    hero: ["Fundir cópias iguais na Oficina", "combate?fusao"], pro: ["Treinar no Elenco", "elenco"],
    item: ["Reparar ou fundir na Oficina", "combate?reparo"], team: ["Usar num deck", "decks"],
  }[entry.kind];
  return (
    <dialog ref={ref} className="drawer detail" data-guide="colecao.detail" aria-labelledby={titleId} onCancel={(e) => { e.preventDefault(); onClose(); }}
      onClick={closeOnBackdrop(onClose)}>
      {entry && (
        <>
          <header className="drawer-head">
            <h2 id={titleId}>{entry.def.name}</h2>
            <button type="button" className="ghost" onClick={onClose}>Voltar</button>
          </header>
          <div className="detail-body">
            {!stack && <p className="small muted">{entry.discovered ? "Descoberta · sem cópias na coleção" : "Ainda não descoberta"}</p>}
            <Card size="l" cat={cat} card={stack?.rep ?? {
              kind: entry.kind, card_id: entry.card_id, rarity: entry.def.required_rarity ?? "common",
            }} />

            {entry.stacks.length > 0 && (
              <section>
                <h3>Suas cópias</h3>
                {entry.stacks.length > 1 && (
                  <div className="chips" role="group" aria-label="Raridade">
                    {entry.stacks.map((s) => (
                      <button key={s.rarity} type="button" className={`chip ${stack === s ? "on" : ""}`} aria-pressed={stack === s}
                        onClick={() => setRarity(s.rarity)}>{RARITY_LABEL[s.rarity]} ×{s.copies.length}</button>
                    ))}
                  </div>
                )}
                <ul className="copies">
                  {stack.copies.map((c) => (
                    <li key={c.id}>
                      <span>{RARITY_LABEL[c.rarity]}</span>
                      {c.kind === "pro" && <span className="muted">nv {c.level} · {c.xp} XP</span>}
                      {cardRate(ctx.me.sponsorship?.rates, c.kind, c.rarity) > 0 && <span className="card-sponsor" title="Patrocínio: Pontos por dia, antes das faixas">+{pts(cardRate(ctx.me.sponsorship.rates, c.kind, c.rarity))}/dia</span>}
                      {c.durability_max ? <span className={c.durability === 0 ? "bad" : "muted"}>durabilidade {c.durability}/{c.durability_max}{brokenDeadline(c) && ` · ${brokenDeadline(c)}`}</span> : null}
                      {c.in_deck && <span className="tag">no deck</span>}
                      {c.in_defense && <span className="tag warn">na defesa</span>}
                      {c.forged && <span className="tag"><Glyph id="anvil" size={12} /> forjada</span>}
                      {c.locked && <span className="tag"><Glyph id="shield-ok" size={12} /> travada</span>}
                      <button type="button" data-guide="colecao.lock" className="ghost small" onClick={() => onLock([c.id], !c.locked)}>
                        {c.locked ? "Destravar" : "Travar"}
                      </button>
                      {has("quick_repair") && c.kind === "item" && c.durability < c.durability_max
                        && <QuickRepair ctx={ctx} card={c} name={entry.def.name} run={run} />}
                      {has("quick_sell") && sellable(c) && (
                        <HoldButton className="small" hold={c.rarity !== "common"}
                          onFire={() => run("quick-sell", { card: c.id }, `+${ctx.me.prices.dismantle[c.rarity]} Fragmentos`)}>
                          Vender · +{ctx.me.prices.dismantle[c.rarity]} <Glyph id="crystal" size={12} /><span className="sr-only"> Fragmentos</span>
                        </HoldButton>
                      )}
                    </li>
                  ))}
                </ul>
                {has("quick_fuse") && pair.length === 2 && (() => {
                  const price = ctx.me.prices.fusion[RARITIES[RARITIES.indexOf(stack.rarity) + 1]];
                  return (
                    <button type="button" className="small" disabled={ctx.me.fragments < price}
                      onClick={async () => { if (await confirmXpLoss(ctx, pair)) run("quick-fuse", { a: pair[0].id, b: pair[1].id }, `${entry.def.name} fundido`); }}>
                      Fundir 1 par · {price} <Glyph id="crystal" size={12} /><span className="sr-only"> Fragmentos</span>
                    </button>
                  );
                })()}
                {stack.copies.length > 1 && (
                  <button type="button" className="ghost small" onClick={() => onLock(stack.copies.map((c) => c.id), !stack.copies.every((c) => c.locked))}>
                    {stack.copies.every((c) => c.locked) ? "Destravar a pilha" : "Travar a pilha"}
                  </button>
                )}
                <p className="small muted" style={{ margin: 0 }}>Carta travada não desmonta, não funde e não é queimada. Ela continua valendo no deck.</p>
              </section>
            )}

            {list.length > 0 && (
              <section>
                <h3>Combina com</h3>
                <ul className="combos">
                  {list.map((x) => (
                    <li key={x.name + x.why}>
                      <span className={x.owned ? "ok" : "muted"} aria-hidden="true">{x.owned ? "✓" : "○"}</span>
                      <b>{x.name}</b> <span className="muted small">{x.why}{x.owned ? " · você tem" : " · você não tem"}</span>
                    </li>
                  ))}
                </ul>
              </section>
            )}

            <div className="row">
              {action && entry.stacks.length > 0 && <button type="button" onClick={() => { onClose(); go(action[1]); }}>{action[0]}</button>}
              {!entry.stacks.length && <button type="button" onClick={() => { onClose(); go("loja"); }}>Procurar na Loja</button>}
            </div>
          </div>
        </>
      )}
    </dialog>
  );
}
