import { useEffect, useMemo, useRef, useState } from "react";
import Card from "../Card.jsx";
import { RARITIES, RARITY_LABEL, api } from "../api.js";
import { KINDS, buildAlbum, cardPower, combos, duplicates, loadSeen, lockReason, markSeen, matches, progress } from "../album.js";
import { ATTR_LABEL } from "../cardStats.js";
import { Glyph } from "../Icons.jsx";
import { Skeleton, Tabs } from "../ui.jsx";
import HelpLink from "../guide/HelpLink.jsx";

// Coleção como álbum (PLAN-DOTA86-008 §2.3, SPEC-DOTA86-009 fase 4): pilhas por carta e raridade, cartas não
// descobertas em silhueta, progresso, abas e chips, detalhe da carta (C4 do PLAN-009) e modo desmontar explícito.
const TAB_LABEL = { all: "Todas", hero: "Heróis", pro: "Pros", item: "Itens", team: "Times" };
const SORTS = {
  power: ["Raridade e poder", (cat) => (a, b) =>
    RARITIES.indexOf(b.rarity) - RARITIES.indexOf(a.rarity) || KINDS.indexOf(a.kind) - KINDS.indexOf(b.kind) ||
    cardPower(cat, b) - cardPower(cat, a)],
  name: ["Nome", () => () => 0],
  recent: ["Mais recentes", () => (a, b) => b.id - a.id],
};
const STATES = [["owned", "Tenho"], ["missing", "Faltam"], ["deck", "No deck"], ["worn", "Desgastadas"]];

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
  const [tab, setTab] = useState("all");
  const [f, setF] = useState({ rarity: null, attr: null, pos: null, state: null, q: "" });
  const [sort, setSort] = useState("power");
  const [showFilters, setShowFilters] = useState(false);   // chips escondidos atrás do botão Filtros (pedido do dono)
  const [mode, setMode] = useState("album");      // "album" | "dismantle"
  const [sel, setSel] = useState(new Set());
  const [detail, setDetail] = useState(null);     // `${kind}:${card_id}`
  const [seen, setSeen] = useState(null);
  const [error, setError] = useState("");

  const load = async () => {
    const [cs, forge] = await Promise.all([api("collection"), api("combat/forge")]);
    setCards(cs);
    setFound(new Set(forge.items.filter((i) => i.discovered).map((i) => i.item_id)));
    setSeen((s) => s ?? loadSeen(me.username, cs));
  };
  useEffect(() => { load().catch((e) => setError(e.message)); }, []);

  const album = useMemo(() => (cards ? buildAlbum(cat, cards, found) : []), [cat, cards, found]);
  const prog = useMemo(() => progress(album), [album]);
  const setFilter = (patch) => setF((x) => ({ ...x, ...patch }));

  const tiles = useMemo(() => {
    const entries = album.filter((e) => (tab === "all" || e.kind === tab) && matches(cat, e, f));
    const owned = entries.flatMap((e) => e.stacks.map((s) => ({ e, s, card: s.rep })));
    const cmp = SORTS[sort][1](cat);
    owned.sort((a, b) => cmp(a.card, b.card) || a.e.def.name.localeCompare(b.e.def.name));
    const rest = entries.filter((e) => !e.stacks.length).sort((a, b) => a.def.name.localeCompare(b.def.name)).map((e) => ({ e, s: null }));
    return [...owned, ...rest];
  }, [album, tab, f, sort, cat]);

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
    const ok = await confirm({
      title: "Desmontar cartas", confirmLabel: `Desmontar ${sel.size}`, danger: true, irreversible: true,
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
  const openDetail = (e) => {
    setDetail(`${e.kind}:${e.card_id}`);
    const ids = e.stacks.flatMap((s) => s.copies.map((c) => c.id));
    if (ids.some((id) => !seen?.has(id))) setSeen((s) => markSeen(me.username, s, ids));
  };
  const detailEntry = detail && album.find((e) => `${e.kind}:${e.card_id}` === detail);

  if (!cards) return <div className="grid"><h1>Coleção</h1>{error ? <div className="error">{error}</div> : <Skeleton cards={12} />}</div>;

  const isNew = (s) => seen && s.copies.some((c) => !seen.has(c.id));
  const showAttr = tab === "all" || tab === "hero" || tab === "item";
  const showPos = tab === "all" || tab === "hero" || tab === "pro";
  const pct = Math.round((100 * prog.all.found) / prog.all.total);
  const active = ["rarity", "attr", "pos", "state"].filter((k) => f[k] != null).length;   // filtros ligados (sem a busca)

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

      <Tabs label="Tipo de carta" guide="colecao.tabs" value={tab} onChange={(v) => { setTab(v); setFilter({ attr: null, pos: null }); }}
        tabs={["all", ...KINDS].map((k) => ({ id: k, label: TAB_LABEL[k], count: `${prog[k].found}/${prog[k].total}` }))} />

      <section className="panel filters" aria-label="Filtros">
        <div className="row filters-bar">
          <input type="search" placeholder="buscar pelo nome" value={f.q} onChange={(e) => setFilter({ q: e.target.value })} aria-label="Buscar carta" />
          <button type="button" className={`filters-toggle ${active ? "on" : ""}`} aria-expanded={showFilters} aria-controls="colecao-filtros"
            onClick={() => setShowFilters((v) => !v)}>
            <Glyph id={showFilters ? "close" : "menu"} size={14} /> Filtros{active ? <span className="tag warn">{active}</span> : null}
          </button>
          {active > 0 && <button type="button" className="ghost small" onClick={() => setFilter({ rarity: null, attr: null, pos: null, state: null })}>Limpar</button>}
          <span className="spacer" />
          <select value={sort} onChange={(e) => setSort(e.target.value)} aria-label="Ordem">
            {Object.entries(SORTS).map(([k, [l]]) => <option key={k} value={k}>Ordem: {l}</option>)}
          </select>
          {mode === "album"
            ? <button type="button" className="danger" onClick={() => setMode("dismantle")}>Desmontar cartas</button>
            : <button type="button" onClick={() => { setMode("album"); setSel(new Set()); }}>Sair do modo desmontar</button>}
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
          Modo desmontar: clique nas cópias para selecionar. Cartas em deck e cópias da Forja não se desmontam.{" "}
          <button type="button" className="ghost small" onClick={() => setSel(new Set(duplicates([...new Set(tiles.map((t) => t.e))])))}>Selecionar as repetidas visíveis</button>
        </p>
      )}

      <div className="cards" data-guide="colecao.cards">
        {mode === "album" && tiles.map(({ e, s }) => (s
          ? <Card key={s.key} cat={cat} card={s.rep} count={s.copies.length} isNew={isNew(s)} onClick={() => openDetail(e)} />
          : <Card key={`${e.kind}:${e.card_id}`} cat={cat} card={{ kind: e.kind, card_id: e.card_id, rarity: "common" }}
              undiscovered={!e.discovered} noCopy={e.discovered} onClick={() => openDetail(e)} />))}
        {mode === "dismantle" && copies.map(({ c }) => (
          <Card key={c.id} cat={cat} card={c} selected={sel.has(c.id)} blocked={lockReason(c)} onClick={() => toggle(c)} />
        ))}
      </div>
      {!tiles.length && <p className="muted">Nenhuma carta com esse filtro.</p>}

      {mode === "dismantle" && (
        <div className="action-bar" role="region" aria-label="Desmontar">
          <span><b>{sel.size}</b> {sel.size === 1 ? "carta" : "cartas"} → <b className="frag">+{gain} Fragmentos</b></span>
          <span className="spacer" />
          {sel.size > 0 && <button type="button" className="ghost" onClick={() => setSel(new Set())}>Limpar</button>}
          <button type="button" className="danger" disabled={!sel.size} onClick={dismantle}>Desmontar {sel.size || ""}</button>
        </div>
      )}

      <Detail cat={cat} entry={detailEntry} cards={cards} onClose={() => setDetail(null)} go={ctx.go} />
    </div>
  );
}

// Detalhe da carta (bíblia §6.3 tamanho L; PLAN-009 C4): todas as cópias, combinações e atalhos.
function Detail({ cat, entry, cards, onClose, go }) {
  const ref = useRef(null);
  const [rarity, setRarity] = useState(null);
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (entry && !d.open) { d.showModal(); setRarity(null); }
    if (!entry && d.open) d.close();
  }, [entry]);
  const owned = useMemo(() => new Set(cards.map((c) => `${c.kind}:${c.card_id}`)), [cards]);
  const stack = entry && (entry.stacks.find((s) => s.rarity === rarity) ?? entry.stacks[0]);
  const list = entry ? combos(cat, entry, owned) : [];
  const action = entry && {
    hero: ["Fundir cópias iguais na Oficina", "combate?fusao"], pro: ["Treinar na Oficina", "combate?treino"],
    item: ["Reparar ou fundir na Oficina", "combate?reparo"], team: ["Usar num deck", "decks"],
  }[entry.kind];
  return (
    <dialog ref={ref} className="drawer detail" data-guide="colecao.detail" aria-label="Detalhe da carta" onCancel={(e) => { e.preventDefault(); onClose(); }}>
      {entry && (
        <>
          <header className="drawer-head">
            <h2>{entry.def.name}</h2>
            <button type="button" className="ghost icon" onClick={onClose} aria-label="Fechar"><Glyph id="close" size={18} /></button>
          </header>
          <div className="detail-body">
            {stack
              ? <Card size="l" cat={cat} card={stack.rep} />
              : <Card size="l" cat={cat} card={{ kind: entry.kind, card_id: entry.card_id, rarity: "common" }} undiscovered={!entry.discovered} noCopy={entry.discovered} />}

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
                      {c.durability_max ? <span className={c.durability === 0 ? "bad" : "muted"}>durabilidade {c.durability}/{c.durability_max}</span> : null}
                      {c.in_deck && <span className="tag">no deck</span>}
                      {c.forged && <span className="tag"><Glyph id="anvil" size={12} /> forjada</span>}
                    </li>
                  ))}
                </ul>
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
