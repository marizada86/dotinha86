import { useEffect, useMemo, useState } from "react";
import Card from "../Card.jsx";
import { RARITIES, RARITY_LABEL, api, cardInfo, levelCap } from "../api.js";
import { fusionGroups } from "../album.js";
import { Glyph } from "../Icons.jsx";
import { CardPicker, Coin, EmptyState, Skeleton, Tabs } from "../ui.jsx";
import HelpLink from "../guide/HelpLink.jsx";
import { OWN, ownSet } from "../ownArt.js";

// Oficina (Fragmentos), antiga Loja de combate (PLAN-DOTA86-008 §2.5, SPEC-DOTA86-009 fase 5): abas Forja · Fusão ·
// Reparo · Treino, cada uma com o contador no rótulo e a prévia do resultado antes de gastar.
const TABS = ["forja", "fusao", "reparo", "treino"];
const next = (r) => RARITIES[RARITIES.indexOf(r) + 1];

// Nível alcançado com o XP total (mesma regra de engine/dota86/economy.level_from_xp; passo vem de cat.rules).
export function levelFromXp(xp, step, max) {
  let level = 1, need = step;
  while (level < max && xp >= need) { xp -= need; level += 1; need = step * level; }
  return level;
}

export default function CombatShop({ ctx }) {
  const { me, cat, refresh, notify } = ctx;
  const initial = window.location.hash.split("?")[1];
  const [tab, setTab] = useState(TABS.includes(initial) ? initial : "forja");
  const [cards, setCards] = useState(null);
  const [forge, setForge] = useState(null);
  const [error, setError] = useState("");
  const load = async () => {
    const [cs, fs] = await Promise.all([api("collection"), api("combat/forge")]);
    setCards(cs);
    setForge(fs);
  };
  useEffect(() => { load().catch((e) => setError(e.message)); }, []);

  const run = async (fn, msg) => {
    setError("");
    try { await fn(); notify(msg); await load(); await refresh(); } catch (e) { setError(e.message); }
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
  };

  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div className="row page-head"><img className="own-img head-art" {...ownSet(OWN.crystal.prism)} alt="" aria-hidden="true" draggable={false} /><h1 style={{ margin: 0 }}>Oficina</h1><HelpLink ctx={ctx} place="combate" /></div>
        <span className="small muted">Gasta Fragmentos (vêm de desmontar cartas e de vitórias) · você tem <Coin kind="fragments" value={me.fragments} /></span>
      </div>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      <Tabs label="Oficina" guide="combate.tabs" value={tab} onChange={(v) => { setTab(v); window.history.replaceState(null, "", `#/combate?${v}`); }}
        tabs={TABS.map((id) => ({ id, ...labels[id] }))} />
      {tab === "forja" && <Forge ctx={ctx} cards={cards} forge={forge} left={forgeLeft} run={run} />}
      {tab === "fusao" && <Fusion ctx={ctx} pairs={pairs} run={run} />}
      {tab === "reparo" && <Repair ctx={ctx} cards={cards} worn={worn} run={run} />}
      {tab === "treino" && <Training ctx={ctx} pros={pros} run={run} />}
    </div>
  );
}

// Forja (PLAN-DOTA86-005): cópia Comum de item descoberto; grátis, com limite diário; não funde nem desmonta.
function Forge({ ctx, cards, forge, left, run }) {
  const { cat } = ctx;
  const [filter, setFilter] = useState("");
  const owned = (id) => {
    const cs = cards.filter((c) => c.kind === "item" && c.card_id === id);
    const broken = cs.filter((c) => c.durability === 0).length;
    return `você tem ${cs.length}${broken ? ` (${broken} ${broken === 1 ? "quebrado" : "quebrados"})` : ""}`;
  };
  const found = forge.items.filter((x) => x.discovered);
  const list = found.filter((x) => x.forgeable)
    .filter((x) => !filter || cat.item[x.item_id]?.name.toLowerCase().includes(filter.toLowerCase()))
    .sort((a, b) => cat.item[a.item_id].name.localeCompare(cat.item[b.item_id].name));
  // preço vem da API (economy.FORGE_PRICE), nunca copiado aqui; 0 = grátis
  const COIN = { fragments: "Fragmentos", points: "Pontos" };
  const priceText = (n) => (n ? `${n} ${COIN[forge.currency] ?? forge.currency}` : "Grátis");
  const prices = [...new Set(forge.items.filter((x) => x.forgeable).map((x) => x.price))];
  const priceLine = prices.length === 1 ? `Preço: ${priceText(prices[0])}` : "Preço no botão de cada item";
  return (
    <section className="panel grid">
      <p className="small muted" style={{ margin: 0 }}>
        Fabrica uma cópia Comum de um item que você já descobriu ({found.length}/{forge.items.length} no álbum). {priceLine}; {forge.cap} por dia.
        Cópias forjadas não se fundem nem se desmontam, mas podem ser queimadas. Itens de requisito Épico ou Lendário só vêm de baú e fusão.
      </p>
      <input type="search" placeholder="filtrar item" value={filter} onChange={(e) => setFilter(e.target.value)} aria-label="Filtrar item" style={{ maxWidth: 320 }} />
      {list.length === 0 ? <EmptyState icon="anvil" text="Nenhum item forjável descoberto ainda. Abra baús na Loja para descobrir itens." /> : (
        <div className="work-list">
          {list.map((x) => (
            <div className="work" key={x.item_id}>
              <Card size="s" cat={cat} card={{ id: `forge-${x.item_id}`, kind: "item", card_id: x.item_id, rarity: "common" }} />
              <span className="small muted">{owned(x.item_id)}</span>
              <button data-guide="combate.forge-action" disabled={left <= 0} onClick={() => run(() => api("combat/forge", { item_id: x.item_id }), `Forjado: ${cat.item[x.item_id].name}`)}>
                <Glyph id="anvil" size={14} /> Forjar · {priceText(x.price)}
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

// Reparo: com Fragmentos ou queimando outra carta (seletor), com a durabilidade final antes de confirmar.
function Repair({ ctx, cards, worn, run }) {
  const { me, cat, confirm } = ctx;
  const [target, setTarget] = useState(null);
  if (!worn.length) return <section className="panel"><EmptyState icon="shield-ok" text="Nenhum item desgastado." /></section>;
  const fodder = target ? cards.filter((c) => c.kind === "item" && !c.in_deck && c.durability > 0 && c.id !== target.id) : [];
  const after = (t, f) => Math.min(t.durability_max, t.durability + f.durability);
  const burn = async (f) => {
    const t = target;
    const ok = await confirm({ title: "Queimar carta", confirmLabel: `Queimar ${cardInfo(cat, f).name}`, danger: true, irreversible: true,
      body: <p><b>{cardInfo(cat, f).name}</b> ({RARITY_LABEL[f.rarity]}) doa {f.durability} de durabilidade e sai da coleção.
        <br /><b>{cardInfo(cat, t).name}</b> fica com <b>{after(t, f)}/{t.durability_max}</b>.</p> });
    if (ok) await run(() => api("combat/burn", { target: t.id, burned: f.id }), `${cardInfo(cat, t).name}: ${after(t, f)}/${t.durability_max}`);
  };
  return (
    <section className="panel grid">
      <p className="small muted" style={{ margin: 0 }}>
        Reparar com Fragmentos: {me.prices.repair_per_point} por ponto. Queimar: outra carta de item (fora de deck) doa a durabilidade que ainda tem.
      </p>
      <div className="work-list">
        {worn.map((c) => {
          const cost = (c.durability_max - c.durability) * me.prices.repair_per_point;
          return (
            <div className="work" key={c.id}>
              <Card size="s" cat={cat} card={c} />
              <span data-guide="combate.repair-bar" className={`segs ${c.durability / c.durability_max <= 0.34 ? "low" : ""}`} title={`durabilidade ${c.durability}/${c.durability_max}`}>
                {Array.from({ length: c.durability_max }, (_, i) => <i key={i} className={i < c.durability ? "on" : ""} />)}
              </span>
              <span className="small">{c.durability}/{c.durability_max}{c.in_deck ? " · no deck" : ""}</span>
              <button data-guide="combate.repair-action" disabled={me.fragments < cost} onClick={() => run(() => api("combat/repair", { card: c.id }), `${cardInfo(cat, c).name} reparado`)}>
                Reparar · {cost} Fragmentos
              </button>
              <button className="ghost" data-guide="combate.burn-action" onClick={() => setTarget(c)}>Queimar outra carta</button>
            </div>
          );
        })}
      </div>
      <CardPicker open={!!target} onClose={() => setTarget(null)} cat={cat} cards={fodder}
        title={target ? `Queimar para reparar ${cardInfo(cat, target).name}` : ""}
        reason={(f) => `doa ${f.durability} → fica ${after(target, f)}/${target.durability_max}`}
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
  if (!pros.length) return <section className="panel"><EmptyState icon="swords" text="Nenhum pro na coleção." /></section>;
  return (
    <section className="panel grid">
      <p className="small muted" style={{ margin: 0 }}>
        1 Fragmento = {perFrag} XP, até {daily} XP por pro por dia. O nível usado no combate respeita o teto da raridade.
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
                      <span>Gastar {f}</span>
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
