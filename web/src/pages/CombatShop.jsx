import { useEffect, useMemo, useRef, useState } from "react";
import Card from "../Card.jsx";
import { RARITIES, RARITY_LABEL, api, cardInfo, levelCap } from "../api.js";
import { fusionGroups } from "../album.js";
import { Glyph } from "../Icons.jsx";
import { CardPicker, Coin, EmptyState, Skeleton, Tabs } from "../ui.jsx";
import HelpLink from "../guide/HelpLink.jsx";
import { OWN, ownSet } from "../ownArt.js";
import { resetText } from "../resetText.js";

// Oficina (Fragmentos), antiga Loja de combate (PLAN-DOTA86-008 §2.5, SPEC-DOTA86-009 fase 5): abas Forja · Fusão ·
// Reparo · Treino, cada uma com o contador no rótulo e a prévia do resultado antes de gastar.
const TABS = ["forja", "fusao", "reparo", "treino", "bancada"];
const next = (r) => RARITIES[RARITIES.indexOf(r) + 1];
// Trava contra clique repetido (PLAN-DOTA86-031 X1): tempo mínimo entre duas ações, mesmo com a API rápida.
const ACTION_GAP_MS = 600;
// aba pedida no endereço ("#/combate?reparo"), ou null
const tabInHash = () => {
  const [route, tab] = window.location.hash.replace(/^#\/?/, "").split("?");
  return route === "combate" && TABS.includes(tab) ? tab : null;
};

// Nível alcançado com o XP total (mesma regra de engine/dota86/economy.level_from_xp; passo vem de cat.rules).
export function levelFromXp(xp, step, max) {
  let level = 1, need = step;
  while (level < max && xp >= need) { xp -= need; level += 1; need = step * level; }
  return level;
}

export default function CombatShop({ ctx }) {
  const { me, cat, refresh, notify } = ctx;
  const [tab, setTab] = useState(() => tabInHash() ?? "forja");
  const busy = useRef(false);
  const [cards, setCards] = useState(null);
  const [forge, setForge] = useState(null);
  const [error, setError] = useState("");
  const load = async () => {
    const [cs, fs] = await Promise.all([api("collection"), api("combat/forge")]);
    setCards(cs);
    setForge(fs);
  };
  useEffect(() => { load().catch((e) => setError(e.message)); }, []);
  // um link para outra aba com a Oficina já aberta (X3)
  useEffect(() => {
    const on = () => { const t = tabInHash(); if (t) setTab(t); };
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);

  // Toda ação que gasta passa por aqui: enquanto uma está no ar, o segundo clique é ignorado (X1).
  const run = async (fn, msg) => {
    if (busy.current) return;
    busy.current = true;
    const gap = new Promise((done) => setTimeout(done, ACTION_GAP_MS));
    setError("");
    try { await fn(); notify(msg); await load(); await refresh(); } catch (e) { setError(e.message); }
    await gap;
    busy.current = false;
  };

  // grupos fundíveis: mesma carta e raridade, fora de deck, não forjada, não travada, não Lendária (album.fusionGroups)
  const pairs = useMemo(() => fusionGroups(cards), [cards]);
  const worn = (cards ?? []).filter((c) => c.kind === "item" && c.durability < c.durability_max);
  const pros = (cards ?? []).filter((c) => c.kind === "pro");

  if (!cards || !forge) return <div className="grid"><h1>Oficina</h1>{error ? <div className="error">{error}</div> : <Skeleton lines={6} />}</div>;

  const forgeLeft = forge.cap - forge.today;
  const labels = {
    forja: { label: "Forja", count: `${forgeLeft}/${forge.cap}` },
    fusao: { label: "Fusão", count: pairs.length },
    reparo: { label: "Reparo", count: worn.length },
    treino: { label: "Treino", count: pros.length },
    bancada: { label: "Bancada" },
  };

  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div className="row page-head"><img className="own-img head-art" {...ownSet(OWN.crystal.prism)} alt="" aria-hidden="true" draggable={false} /><h1 style={{ margin: 0 }}>Oficina</h1><HelpLink ctx={ctx} place="combate" /></div>
        <span className="small muted">Gasta Fragmentos (vêm de desmontar cartas e de vitórias) · você tem <Coin kind="fragments" value={me.fragments} /></span>
      </div>
      {error && <div className="error work-error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      <Tabs label="Oficina" guide="combate.tabs" value={tab} onChange={(v) => { setTab(v); window.history.replaceState(null, "", `#/combate?${v}`); }}
        tabs={TABS.map((id) => ({ id, ...labels[id] }))} />
      {tab === "forja" && <Forge ctx={ctx} cards={cards} forge={forge} left={forgeLeft} run={run} />}
      {tab === "fusao" && <Fusion ctx={ctx} pairs={pairs} run={run} />}
      {tab === "reparo" && <Repair ctx={ctx} cards={cards} worn={worn} forge={forge} run={run} />}
      {tab === "treino" && <Training ctx={ctx} pros={pros} run={run} />}
      {tab === "bancada" && <Bench ctx={ctx} run={run} />}
    </div>
  );
}

// Bancada (PLAN-DOTA86-028 B-003): Melhorias de conveniência. Pede uso (feito à mão) e custa Fragmentos; permanente.
function Bench({ ctx, run }) {
  const { me, confirm } = ctx;
  const [perks, setPerks] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => { api("perks").then(setPerks, (e) => setError(e.message)); }, []);
  const buy = async (x) => {
    const ok = await confirm({ title: `Liberar ${x.name}`, confirmLabel: `Liberar por ${x.fragments} Fragmentos`,
      body: <p>{x.description} Custa <b>{x.fragments} Fragmentos</b> e vale para sempre nesta conta.</p> });
    if (ok) await run(async () => setPerks(await api("perks/buy", { id: x.id })), `Melhoria liberada: ${x.name}`);
  };
  if (!perks) return <section className="panel">{error ? <div className="error" role="alert">{error}</div> : <Skeleton lines={3} />}</section>;
  return (
    <section className="panel grid">
      <p className="small muted" style={{ margin: 0 }}>Melhorias facilitam a rotina e nunca dão poder de combate. Cada uma pede uso e custa Fragmentos.</p>
      {perks.map((x) => {
        const left = x.need.count - x.need.have;
        const short = x.fragments - me.fragments;
        const why = left > 0 ? `faltam ${left} baús abertos` : short > 0 ? `faltam ${short} Fragmentos` : "";
        return (
          <div className="grid" key={x.id} style={{ gap: 6 }}>
            <h3 style={{ margin: 0 }}>{x.name}</h3>
            <p style={{ margin: 0 }}>{x.description}</p>
            {x.owned ? <p className="ok" style={{ margin: 0 }}><Glyph id="shield-ok" size={16} /> Liberada</p> : (
              <>
                <label className="small">Baús abertos: {x.need.have} de {x.need.count}
                  <progress value={x.need.have} max={x.need.count} style={{ display: "block", width: "min(320px, 100%)" }} />
                </label>
                <div className="row">
                  <button type="button" className="primary" disabled={!!why} onClick={() => buy(x)}>
                    <Glyph id="crystal" size={16} /> Liberar · {x.fragments} Fragmentos
                  </button>
                  {why && <span className="small muted">{why}</span>}
                </div>
              </>
            )}
          </div>
        );
      })}
    </section>
  );
}

// Forja (PLAN-DOTA86-005): cópia Comum de item descoberto; grátis, com limite diário; não funde nem desmonta.
function Forge({ ctx, cards, forge, left, run }) {
  const { cat } = ctx;
  const [filter, setFilter] = useState("");
  // A Forja exige a posse (PLAN-DOTA86-022): uma cópia que não seja da Forja. Item descoberto sem a carta aparece, travado.
  const owned = (id) => {
    const cs = cards.filter((c) => c.kind === "item" && c.card_id === id);
    const real = cs.filter((c) => !c.forged).length;
    const forged = cs.length - real;
    const broken = cs.filter((c) => c.durability === 0).length;
    if (!real) return `sem a carta${forged ? ` (só ${forged} ${forged === 1 ? "forjada" : "forjadas"})` : ""}: ganhe ou compre de novo`;
    return `você tem ${real}${forged ? ` + ${forged} ${forged === 1 ? "forjada" : "forjadas"}` : ""}${broken ? ` (${broken} ${broken === 1 ? "quebrado" : "quebrados"})` : ""}`;
  };
  const found = forge.items.filter((x) => x.discovered);
  const list = found.filter((x) => x.forgeable)
    .filter((x) => !filter || cat.item[x.item_id]?.name.toLowerCase().includes(filter.toLowerCase()))
    .sort((a, b) => (Number(b.owned) - Number(a.owned)) || cat.item[a.item_id].name.localeCompare(cat.item[b.item_id].name));
  const heldCount = forge.items.filter((x) => x.owned && x.forgeable).length;
  // preço vem da API (economy.FORGE_PRICE), nunca copiado aqui; 0 = grátis
  const COIN = { fragments: "Fragmentos", points: "Pontos" };
  const priceText = (n) => (n ? `${n} ${COIN[forge.currency] ?? forge.currency}` : "Grátis");
  const prices = [...new Set(forge.items.filter((x) => x.forgeable).map((x) => x.price))];
  const priceLine = prices.length === 1 ? `Preço: ${priceText(prices[0])}` : "Preço no botão de cada item";
  return (
    <section className="panel grid">
      {left <= 0 && (
        <p className="forge-used" role="status">
          <Glyph id="anvil" size={16} /> <b>Forja de hoje usada.</b> Volta {resetText(ctx.me.today.resets_at)}.
        </p>
      )}
      <p className="small muted" style={{ margin: 0 }}>
        Fabrica uma cópia Comum de um item que você <b>tem na coleção agora</b> ({heldCount} {heldCount === 1 ? "item serve" : "itens servem"} hoje). {priceLine}; {forge.cap} por dia.
        Cópia da Forja não conta como posse, e quem desmonta ou queima a última cópia de um item perde o direito de forjá-lo até ganhá-lo de novo.
        Cópias forjadas não se fundem nem se desmontam, mas podem ser queimadas. Itens de requisito Épico ou Lendário só vêm de baú e fusão.
      </p>
      <input type="search" placeholder="filtrar item" value={filter} onChange={(e) => setFilter(e.target.value)} aria-label="Filtrar item" style={{ maxWidth: 320 }} />
      {list.length === 0 ? <EmptyState icon="anvil" text="Nenhum item forjável na coleção. Abra baús na Loja para ganhar itens." /> : (
        <div className="work-list">
          {list.map((x) => (
            <div className="work" key={x.item_id}>
              <Card size="s" cat={cat} card={{ id: `forge-${x.item_id}`, kind: "item", card_id: x.item_id, rarity: "common" }} />
              <span className="small muted">{owned(x.item_id)}</span>
              <button data-guide="combate.forge-action" disabled={left <= 0 || !x.owned} title={x.owned ? undefined : "Você precisa ter a carta na coleção para forjar"}
                onClick={() => run(() => api("combat/forge", { item_id: x.item_id }), `Forjado: ${cat.item[x.item_id].name}`)}>
                <Glyph id="anvil" size={14} /> {x.owned ? `Forjar · ${priceText(x.price)}` : "Sem a carta"}
              </button>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

// Fusão: "2 × Comum → 1 Rara", lado a lado.
function Fusion({ ctx, pairs, run }) {
  const { me, cat, confirm } = ctx;
  if (!pairs.length) return <section className="panel"><EmptyState icon="crystal" text="Nenhum par de cartas iguais fora dos decks. Duas cópias da mesma carta e raridade sobem um degrau." /></section>;

  // Fusão em lote (PLAN-019 S-002): todos os pares possíveis (4 cópias rendem 2 pares), do mais barato ao mais caro,
  // até o teto por pedido e até onde os Fragmentos chegam. O servidor valida tudo antes de cobrar.
  const cost = (a) => me.prices.fusion[next(a.rarity)];
  const all = pairs.flatMap((l) => Array.from({ length: Math.floor(l.length / 2) }, (_, i) => [l[2 * i], l[2 * i + 1]]))
    .sort((x, y) => cost(x[0]) - cost(y[0]));
  const batch = [];
  let spent = 0;
  for (const pair of all) {
    if (batch.length >= me.prices.fuse_batch_max || spent + cost(pair[0]) > me.fragments) break;
    batch.push(pair);
    spent += cost(pair[0]);
  }
  const fuseAll = async () => {
    const lines = Object.entries(batch.reduce((m, [a]) => {
      const k = `${RARITY_LABEL[a.rarity]} → ${RARITY_LABEL[next(a.rarity)]}`;
      m[k] = (m[k] ?? 0) + 1;
      return m;
    }, {}));
    const ok = await confirm({
      title: "Fundir em lote", confirmLabel: `Fundir ${batch.length} ${batch.length === 1 ? "par" : "pares"}`, danger: false, irreversible: true,
      body: (
        <>
          <ul className="small" style={{ margin: 0, paddingLeft: 18 }}>{lines.map(([k, n]) => <li key={k}>{n} × {k}</li>)}</ul>
          <p style={{ margin: "8px 0 0" }}>Custa <b>{spent} Fragmentos</b>. Se um par falhar, nada é cobrado.</p>
        </>
      ),
    });
    if (ok) await run(() => api("combat/fuse-batch", { pairs: batch.map(([a, b]) => [a.id, b.id]) }), `${batch.length} ${batch.length === 1 ? "fusão feita" : "fusões feitas"}`);
  };

  return (
    <section className="panel grid">
      <p className="small muted" style={{ margin: 0 }}>Duas cópias iguais (mesma carta e raridade, fora de deck e sem trava) viram uma cópia da raridade seguinte.</p>
      {all.length > 1 && (
        <div className="row" style={{ justifyContent: "space-between" }}>
          <span className="small">Dá para fundir <b>{all.length}</b> pares{all.length > me.prices.fuse_batch_max ? ` (até ${me.prices.fuse_batch_max} por vez)` : ""}.</span>
          <button type="button" className="primary" data-guide="combate.fuse-batch" disabled={batch.length < 2} onClick={fuseAll}>
            Fundir em lote · {batch.length} {batch.length === 1 ? "par" : "pares"} · {spent} Fragmentos
          </button>
        </div>
      )}
      {pairs.map((l) => {
        const [a, b] = l;
        const to = next(a.rarity);
        const cost = me.prices.fusion[to];
        const name = cardInfo(cat, a).name;
        return (
          <div className="fusion" key={a.id}>
            <div className="fusion-in">
              <Card cat={cat} card={a} />
              <span className="op">+</span>
              <Card cat={cat} card={b} />
            </div>
            <span className="op arrow" aria-hidden="true">→</span>
            <div className="fusion-out">
              <Card cat={cat} card={{ ...a, id: `fused-${a.id}`, rarity: to, in_deck: false }} />
            </div>
            <div className="fusion-act">
              <p className="small" style={{ margin: 0 }}>2 × {RARITY_LABEL[a.rarity]} → 1 <b>{RARITY_LABEL[to]}</b>{l.length > 2 ? ` · você tem ${l.length}` : ""}</p>
              <button className="primary" data-guide="combate.fuse-action" disabled={me.fragments < cost}
                onClick={() => run(() => api("combat/fuse", { a: a.id, b: b.id }), `${name} agora é ${RARITY_LABEL[to]}`)}>
                Fundir · {cost} Fragmentos
              </button>
            </div>
          </div>
        );
      })}
    </section>
  );
}

// Reparo (PLAN-DOTA86-022 U3): Reparar tudo e Reparar o que couber (lote, um só débito), Forja grátis do dia (forja a
// cópia e já a queima no item gasto), queima das cópias forjadas sugeridas e o seletor para queimar outra carta.
// Itens de deck vêm primeiro e, depois, os mais gastos. Cada ação mostra o custo ou o ganho antes.
const REPAIR_BATCH_MAX = 60;
function Repair({ ctx, cards, worn: wornRaw, forge, run }) {
  const { me, cat, confirm } = ctx;
  const [target, setTarget] = useState(null);
  const per = me.prices.repair_per_point;
  const cost = (c) => (c.durability_max - c.durability) * per;
  const missing = (c) => c.durability_max - c.durability;
  const worn = useMemo(() => wornRaw.slice().sort((x, y) => (Number(y.in_deck) - Number(x.in_deck)) || (missing(y) - missing(x))), [wornRaw]);
  if (!worn.length) return <section className="panel"><EmptyState icon="shield-ok" text="Nenhum item desgastado." /></section>;

  const forgeLeft = forge.cap - forge.today;
  // a Forja exige a posse de um item que ela aceite (PLAN-DOTA86-022): sem ele, o atalho de reparo não aparece
  const canForge = forgeLeft > 0 && forge.items.some((x) => x.owned && x.forgeable);
  // cópias forjadas são material de queima: não entram no "Reparar tudo" (pagar para reparar o que vai ser queimado seria perda)
  const real = worn.filter((c) => !c.forged);
  const batch = real.slice(0, REPAIR_BATCH_MAX);
  const total = batch.reduce((s, c) => s + cost(c), 0);
  const fit = [];
  let spent = 0;
  for (const c of batch) if (spent + cost(c) <= me.fragments) { fit.push(c); spent += cost(c); }
  // cópias forjadas livres (fora de deck, sem trava) doam a durabilidade que têm aos itens mais gastos
  const spare = cards.filter((c) => c.kind === "item" && c.forged && !c.in_deck && !c.locked && c.durability > 0)
    .sort((x, y) => y.durability - x.durability);
  const plan = [];
  let gain = 0;
  const used = new Set();
  for (const t of worn.filter((c) => !c.forged)) {
    let need = missing(t);
    for (const s of spare) {
      if (need <= 0) break;
      if (used.has(s.id)) continue;
      used.add(s.id);
      plan.push([t.id, s.id]);
      gain += Math.min(need, s.durability);
      need -= s.durability;
    }
  }
  const firstTarget = worn.find((c) => !c.forged);
  const name = (c) => cardInfo(cat, c).name;

  const repairMany = async (list, title) => {
    const sum = list.reduce((s, c) => s + cost(c), 0);
    const inDeck = list.filter((c) => c.in_deck).length;
    const ok = await confirm({ title, confirmLabel: `Reparar por ${sum} Fragmentos`,
      body: <p>{list.length} {list.length === 1 ? "item volta" : "itens voltam"} à durabilidade máxima{inDeck ? `, ${inDeck} deles em decks` : ""}.
        Custa <b>{sum} Fragmentos</b> (você tem {me.fragments}).{real.length > batch.length ? ` Cada pedido repara até ${REPAIR_BATCH_MAX} itens.` : ""}</p> });
    if (ok) await run(() => api("combat/repair-batch", { cards: list.map((c) => c.id), expected_cost: sum }), `${list.length} ${list.length === 1 ? "item reparado" : "itens reparados"}`);
  };
  const forgeRepair = (c) => run(() => api("combat/forge-repair", { target: c.id }), `${name(c)}: reparado com a Forja`);
  const burnSuggested = async () => {
    const ok = await confirm({ title: "Queimar cópias forjadas", confirmLabel: `Queimar ${plan.length} ${plan.length === 1 ? "cópia" : "cópias"}`, danger: true, irreversible: true,
      body: <p>{plan.length} {plan.length === 1 ? "cópia forjada doa" : "cópias forjadas doam"} a durabilidade que ainda {plan.length === 1 ? "tem" : "têm"} (+{gain} no total)
        e saem da coleção. Só entram cópias da Forja, fora de deck e sem trava.</p> });
    if (ok) await run(() => api("combat/burn-batch", { pairs: plan }), `Queima feita: +${gain} de durabilidade`);
  };
  const burn = async (f) => {
    const t = target;
    const after = Math.min(t.durability_max, t.durability + f.durability);
    const ok = await confirm({ title: "Queimar carta", confirmLabel: `Queimar ${cardInfo(cat, f).name}`, danger: true, irreversible: true,
      body: <p><b>{cardInfo(cat, f).name}</b> ({RARITY_LABEL[f.rarity]}) doa {f.durability} de durabilidade e sai da coleção.
        <br /><b>{cardInfo(cat, t).name}</b> fica com <b>{after}/{t.durability_max}</b>.</p> });
    if (ok) await run(() => api("combat/burn", { target: t.id, burned: f.id }), `${cardInfo(cat, t).name}: ${after}/${t.durability_max}`);
  };
  const fodder = target ? cards.filter((c) => c.kind === "item" && !c.in_deck && c.durability > 0 && c.id !== target.id)
    .sort((x, y) => (Number(y.forged) - Number(x.forged)) || (RARITIES.indexOf(x.rarity) - RARITIES.indexOf(y.rarity))) : [];

  return (
    <section className="panel grid">
      <div className="repair-bar grid" data-guide="combate.repair-bar-all">
        <p style={{ margin: 0 }}>
          <b>{real.length}</b> {real.length === 1 ? "item desgastado" : "itens desgastados"}. Reparar {real.length === 1 ? "ele" : "tudo"} custa{" "}
          <b>{total} Fragmentos</b> <span className="muted small">(você tem {me.fragments}; {per} por ponto)</span>.{worn.length > real.length ? ` ${worn.length - real.length} cópia(s) forjada(s) ficam de fora: servem para queimar.` : ""}
        </p>
        <div className="row">
          <button type="button" className="primary" data-guide="combate.repair-all" disabled={me.fragments < total || total === 0} onClick={() => repairMany(batch, "Reparar tudo")}>
            Reparar tudo · {total} Fragmentos
          </button>
          {me.fragments < total && fit.length > 0 && (
            <button type="button" data-guide="combate.repair-fit" onClick={() => repairMany(fit, "Reparar o que couber")}>
              Reparar o que couber · {fit.length} {fit.length === 1 ? "item" : "itens"} · {spent} Fragmentos
            </button>
          )}
          {canForge && firstTarget && (
            <button type="button" data-guide="combate.forge-repair-top" onClick={() => forgeRepair(firstTarget)}
              title="Forja uma cópia Comum, grátis, e a queima no item mais gasto (usa uma Forja do dia)">
              <Glyph id="anvil" size={14} /> Forja grátis no mais gasto
            </button>
          )}
          {plan.length > 0 && (
            <button type="button" data-guide="combate.burn-suggested" onClick={burnSuggested}>
              Queimar sugeridas · {plan.length} {plan.length === 1 ? "cópia" : "cópias"} · +{gain}
            </button>
          )}
        </div>
        <p className="small muted" style={{ margin: 0 }}>
          Forja grátis hoje: {forgeLeft}/{forge.cap}{forgeLeft <= 0 ? ` (volta ${resetText(me.today.resets_at)})` : ""}. Queimar outra carta: ela doa a durabilidade que ainda tem (fora de deck).
        </p>
      </div>
      <div className="work-list">
        {worn.map((c) => (
          <div className="work" key={c.id}>
            <Card size="s" cat={cat} card={c} />
            <span data-guide="combate.repair-bar" className={`segs ${c.durability / c.durability_max <= 0.34 ? "low" : ""}`} title={`durabilidade ${c.durability}/${c.durability_max}`}>
              {Array.from({ length: c.durability_max }, (_, i) => <i key={i} className={i < c.durability ? "on" : ""} />)}
            </span>
            <span className="small">{c.durability}/{c.durability_max}{c.in_deck ? " · no deck" : ""}</span>
            <button data-guide="combate.repair-action" disabled={me.fragments < cost(c)} onClick={() => run(() => api("combat/repair", { card: c.id }), `${name(c)} reparado`)}>
              Reparar · {cost(c)} Fragmentos
            </button>
            {canForge && !c.forged && (
              <button className="ghost" onClick={() => forgeRepair(c)} title="Forja uma cópia Comum, grátis, e a queima neste item">
                <Glyph id="anvil" size={14} /> Forja grátis
              </button>
            )}
            <button className="ghost" data-guide="combate.burn-action" onClick={() => setTarget(c)}>Queimar outra carta</button>
          </div>
        ))}
      </div>
      <CardPicker open={!!target} onClose={() => setTarget(null)} cat={cat} cards={fodder}
        title={target ? `Queimar para reparar ${cardInfo(cat, target).name}` : ""}
        reason={(f) => `${f.forged ? "cópia forjada · " : ""}doa ${f.durability} → fica ${Math.min(target.durability_max, target.durability + f.durability)}/${target.durability_max}`}
        onPick={burn} />
    </section>
  );
}

// Treino: "Gastar 10 / 50 / 100 Fragmentos" com a prévia "+300 XP → nível 7 (teto 15)".
function Training({ ctx, pros, run }) {
  const { me, cat } = ctx;
  const step = cat.rules.xp_per_level_step;
  const max = cat.rules.max_level;
  const perFrag = me.prices.training_xp_per_fragment;
  const daily = me.prices.daily_training_xp;
  if (!pros.length) return <section className="panel"><EmptyState icon="swords" text="Nenhum pro-player na coleção." /></section>;
  return (
    <section className="panel grid">
      <p className="small muted" style={{ margin: 0 }}>
        1 Fragmento = {perFrag} XP, até {daily} XP por pro-player por dia. O nível usado no combate respeita o teto da raridade.
      </p>
      <div className="work-list">
        {pros.map((c) => {
          const cap = levelCap(c.rarity, cat.pro[c.card_id]?.required_rarity ?? "common", cat.rules);
          const left = daily - (c.trained_today ?? 0);
          return (
            <div className="work train" key={c.id}>
              <Card size="s" cat={cat} card={c} />
              <span className="small muted">nv {c.level} · teto {cap} · hoje {c.trained_today ?? 0}/{daily} XP</span>
              <div className="train-opts" data-guide="combate.train-options">
                {[10, 50, 100].map((f) => {
                  const xp = f * perFrag;
                  const lv = levelFromXp(c.xp + xp, step, max);
                  const blocked = me.fragments < f ? "Fragmentos insuficientes" : xp > left ? `passa do limite do dia (restam ${left} XP)` : "";
                  return (
                    <button key={f} disabled={!!blocked} title={blocked || undefined}
                      onClick={() => run(() => api("combat/train", { card: c.id, fragments: f }), `+${xp} XP · ${cardInfo(cat, c).name}`)}>
                      <span>Gastar {f} Fragmentos</span>
                      <small>+{xp} XP → nv {lv}{lv > cap ? ` (teto ${cap})` : ""}</small>
                    </button>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
