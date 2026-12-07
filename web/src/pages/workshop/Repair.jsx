import { useEffect, useState } from "react";
import { RARITIES, RARITY_LABEL, api, cardInfo } from "../../api.js";
import { Glyph } from "../../Icons.jsx";
import { CardPicker, EmptyState } from "../../ui.jsx";
import { brokenDeadline } from "../../brokenItem.js";
import { resetText } from "../../resetText.js";
import { missing, repairOrder } from "./plan.js";
import PerkLock, { LockedPerkButton } from "./PerkLock.jsx";
import { DeckSections, DeckTag, FavoriteItemButton, Frags, WorkRow } from "./Row.jsx";

// Reparo (PLAN-DOTA86-022 U3): Reparar tudo e Reparar o que couber (lote, um só débito), Forja grátis do dia (forja a
// cópia e já a queima no item gasto), queima das cópias forjadas sugeridas e o seletor para queimar outra carta.
// Itens de deck vêm primeiro e, depois, os mais gastos. Cada ação mostra o custo ou o ganho antes. Na linha fica só
// "Reparar"; as outras duas vias ficam em "Mais" (PLAN-DOTA86-031 O4).
const REPAIR_BATCH_MAX = 60;

export default function Repair({ ctx, cards, worn: wornRaw, forge, run, places }) {
  const { me, cat, confirm } = ctx;
  const [target, setTarget] = useState(null);
  const [selectedIds, setSelectedIds] = useState([]);
  const [onlyFavorites, setOnlyFavorites] = useState(false);
  const favorites = new Set(forge.favorite_items ?? []);
  const isFavorite = (c) => favorites.has(c.card_id);
  const per = me.prices.repair_per_point;
  const has = (id) => !!me.perks?.includes(id);
  const [bulk, smith, triage] = [has("repair_all"), has("forge_repair"), has("triage")];
  const cost = (c) => missing(c) * per;
  const worn = repairOrder(wornRaw);

  const forgeLeft = forge.cap - forge.today;
  // a Forja exige a posse de um item que ela aceite (PLAN-DOTA86-022): sem ele, o atalho de reparo não aparece
  const forgeable = forge.items.some((x) => x.owned && x.forgeable);
  const canForge = forgeLeft > 0 && forgeable;
  // a cópia forjada nasce com o meio da faixa Comum: é o que a Forja grátis devolve, até o que falta
  const forgeGain = (c) => Math.min(missing(c), cat.rules.rarity_durability.common);
  // cópias forjadas são material de queima: não entram no "Reparar tudo" (pagar para reparar o que vai ser queimado seria perda)
  const real = worn.filter((c) => !c.forged);
  const batch = real.slice(0, REPAIR_BATCH_MAX);
  const favoriteBatch = real.filter(isFavorite).slice(0, REPAIR_BATCH_MAX);
  const favoriteCost = favoriteBatch.reduce((sum, c) => sum + cost(c), 0);
  const batchKey = batch.map((c) => c.id).join(",");
  const selected = batch.filter((c) => selectedIds.includes(c.id));
  const selectedCost = selected.reduce((sum, c) => sum + cost(c), 0);
  useEffect(() => {
    const visible = new Set(batch.map((c) => c.id));
    setSelectedIds((ids) => {
      const next = ids.filter((id) => visible.has(id));
      return next.length === ids.length ? ids : next;
    });
  }, [batchKey]);
  if (!worn.length) return <section className="panel"><EmptyState icon="shield-ok" text="Nenhum item desgastado." /></section>;
  const total = batch.reduce((s, c) => s + cost(c), 0);
  const fit = [];
  let spent = 0;
  for (const c of batch) if (spent + cost(c) <= me.fragments) { fit.push(c); spent += cost(c); }
  // cópias forjadas livres (fora de deck, sem trava) doam a durabilidade que têm aos itens mais gastos
  const spare = cards.filter((c) => c.kind === "item" && c.forged && !c.in_deck && !c.in_defense && !c.locked && c.durability > 0)
    .sort((x, y) => y.durability - x.durability);
  const plan = [];
  let gain = 0;
  const used = new Set();
  for (const t of real) {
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
  const firstTarget = real[0];
  const name = (c) => cardInfo(cat, c).name;

  const repairMany = async (list, title, endpoint = "combat/repair-batch") => {
    const sum = list.reduce((s, c) => s + cost(c), 0);
    const inDeck = list.filter((c) => c.in_deck).length;
    const ok = await confirm({ sure: "reparos", title, confirmLabel: `Reparar por ${sum} Fragmentos`,
      body: <>
        <p>{list.length} {list.length === 1 ? "item volta" : "itens voltam"} à durabilidade máxima{inDeck ? `, ${inDeck} deles em decks` : ""}.
          Custa <b>{sum} Fragmentos</b> (você tem {me.fragments}).{real.length > batch.length ? ` Cada pedido repara até ${REPAIR_BATCH_MAX} itens.` : ""}</p>
        <ul>{list.map((c) => <li key={c.id}>{name(c)} · {c.durability}/{c.durability_max} → {c.durability_max}/{c.durability_max} · {cost(c)} Fragmentos</li>)}</ul>
      </> });
    if (ok) await run(() => api(endpoint, { cards: list.map((c) => c.id), expected_cost: sum }), `${list.length} ${list.length === 1 ? "item reparado" : "itens reparados"}`);
  };
  const forgeRepair = (c) => run(() => api("combat/forge-repair", { target: c.id }), `${name(c)}: reparado com a Forja`);
  const burnSuggested = async () => {
    const ok = await confirm({ sure: "queimas", title: "Queimar cópias forjadas", confirmLabel: `Queimar ${plan.length} ${plan.length === 1 ? "cópia" : "cópias"}`, danger: true, irreversible: true,
      body: <p>{plan.length} {plan.length === 1 ? "cópia forjada doa" : "cópias forjadas doam"} a durabilidade que ainda {plan.length === 1 ? "tem" : "têm"} (+{gain} no total)
        e saem da coleção. Só entram cópias da Forja, fora de deck e sem trava.</p> });
    if (ok) await run(() => api("combat/burn-batch", { pairs: plan }), `Queima feita: +${gain} de durabilidade`);
  };
  const burn = async (f) => {
    const t = target;
    const after = Math.min(t.durability_max, t.durability + f.durability);
    const ok = await confirm({ title: "Queimar carta", confirmLabel: `Queimar ${name(f)}`, danger: true, irreversible: true,
      body: <p><b>{name(f)}</b> ({RARITY_LABEL[f.rarity]}) doa {f.durability} de durabilidade e sai da coleção.
        <br /><b>{name(t)}</b> fica com <b>{after}/{t.durability_max}</b>.</p> });
    if (ok) await run(() => api("combat/burn", { target: t.id, burned: f.id }), `${name(t)}: ${after}/${t.durability_max}`);
  };
  const fodder = target ? cards.filter((c) => c.kind === "item" && !c.in_deck && !c.in_defense && c.durability > 0 && c.id !== target.id)
    .sort((x, y) => (Number(y.forged) - Number(x.forged)) || (RARITIES.indexOf(x.rarity) - RARITIES.indexOf(y.rarity))) : [];

  const row = (c) => (
    <WorkRow key={c.id} cat={cat} card={c} name={name(c)} guide="combate.repair-more"
      tag={<>{c.in_defense && <span className="tag warn">na defesa</span>}
        {c.in_deck && <DeckTag place={places.byCard.get(c.id) ?? { deck: "um deck", pos: null }} />}
        {c.forged && <span className="tag"><Glyph id="anvil" size={12} /> forjada</span>}</>}
      state={(
        <span className="wk-dur">
          <span data-guide="combate.repair-bar" className={`segs ${c.durability / c.durability_max <= 0.34 ? "low" : ""}`} aria-hidden="true">
            {Array.from({ length: c.durability_max }, (_, i) => <i key={i} className={i < c.durability ? "on" : ""} />)}
          </span>
          <span className="small"><span className="sr-only">durabilidade </span>{c.durability}/{c.durability_max}{c.durability === 0 ? ` · quebrado${brokenDeadline(c) ? `, ${brokenDeadline(c)}` : ""}` : ""}</span>
        </span>
      )}
      action={(
        <>
          <FavoriteItemButton itemId={c.card_id} name={name(c)} favorite={isFavorite(c)} run={run} />
          <button type="button" data-guide="combate.repair-action" disabled={me.fragments < cost(c)}
            onClick={() => run(() => api("combat/repair", { card: c.id }), `${name(c)} reparado`)}>
            Reparar <Frags value={cost(c)} />
          </button>
          {me.fragments < cost(c) && <span className="small muted">faltam {cost(c) - me.fragments} Fragmentos</span>}
        </>
      )}
      more={(
        <>
          {canForge && !c.forged && (
            <LockedPerkButton ctx={ctx} perk="forge_repair"><button type="button" disabled={!smith} onClick={() => forgeRepair(c)} title="Forja uma cópia Comum, grátis, e a queima neste item">
              <Glyph id="anvil" size={14} /> Forja grátis · +{forgeGain(c)}
            </button></LockedPerkButton>
          )}
          {canForge && !c.forged && !smith && <PerkLock names={["Fornalha"]} />}
          {forgeable && forgeLeft <= 0 && !c.forged && <span className="small muted">Forja grátis volta {resetText(me.today.resets_at)}.</span>}
          <button type="button" data-guide="combate.burn-action" onClick={() => setTarget(c)}>Queimar outra carta</button>
        </>
      )} />
  );
  const visible = onlyFavorites ? worn.filter(isFavorite) : worn;
  const mine = visible.filter((c) => c.in_deck);
  const rest = visible.filter((c) => !c.in_deck);

  return (
    <section className="panel grid wk">
      <div className="repair-bar grid" data-guide="combate.repair-bar-all">
        <p style={{ margin: 0 }}>
          <b>{real.length}</b> {real.length === 1 ? "item desgastado" : "itens desgastados"}. Reparar {real.length === 1 ? "ele" : "tudo"} custa{" "}
          <b>{total} Fragmentos</b> <span className="muted small">({per} por ponto)</span>.{worn.length > real.length ? ` ${worn.length - real.length} cópia(s) forjada(s) ficam de fora: servem para queimar.` : ""}
        </p>
        <div className="wk-batch">
          <LockedPerkButton ctx={ctx} perk="repair_all"><button type="button" className="primary" data-guide="combate.repair-all" disabled={!bulk || me.fragments < total || total === 0} onClick={() => repairMany(batch, "Reparar tudo")}>
            Reparar tudo · <Frags value={total} />
          </button></LockedPerkButton>
          {favoriteBatch.length > 0 && (
            <button type="button" disabled={me.fragments < favoriteCost}
              onClick={() => repairMany(favoriteBatch, "Reparar favoritas", "combat/repair-favorites")}>
              Reparar favoritas · <Frags value={favoriteCost} />
            </button>
          )}
          {me.fragments < total && fit.length > 0 && (
            <button type="button" data-guide="combate.repair-fit" disabled={!bulk} onClick={() => repairMany(fit, "Reparar o que couber")}>
              Reparar o que couber · {fit.length} {fit.length === 1 ? "item" : "itens"} · <Frags value={spent} />
            </button>
          )}
          {canForge && firstTarget && (
            <LockedPerkButton ctx={ctx} perk="forge_repair"><button type="button" data-guide="combate.forge-repair-top" disabled={!smith} onClick={() => forgeRepair(firstTarget)}
              title="Forja uma cópia Comum, grátis, e a queima no item mais gasto (usa uma Forja do dia)">
              <Glyph id="anvil" size={14} /> Forja grátis no mais gasto · +{forgeGain(firstTarget)}
            </button></LockedPerkButton>
          )}
          {plan.length > 0 && (
            <LockedPerkButton ctx={ctx} perk="triage"><button type="button" data-guide="combate.burn-suggested" disabled={!triage} onClick={burnSuggested}>
              Queimar sugeridas · {plan.length} {plan.length === 1 ? "cópia" : "cópias"} · +{gain}
            </button></LockedPerkButton>
          )}
        </div>
        <PerkLock names={[!bulk && "Bancada de reparo", !smith && canForge && firstTarget && "Fornalha", !triage && plan.length > 0 && "Triagem"].filter(Boolean)} />
        {bulk && me.fragments < total && <p className="small muted" style={{ margin: 0 }}>Para reparar tudo faltam {total - me.fragments} Fragmentos.</p>}
        {favoriteCost > me.fragments && <p className="small muted" style={{ margin: 0 }}>Para reparar favoritas faltam {favoriteCost - me.fragments} Fragmentos.</p>}
        <p className="small muted" style={{ margin: 0 }}>
          Forja grátis hoje: {forgeLeft}/{forge.cap}{forgeLeft <= 0 ? ` (volta ${resetText(me.today.resets_at)})` : ""}. Em "Mais", cada item tem a Forja grátis e Queimar outra carta.
        </p>
      </div>
      {bulk && (
        <section className="repair-select grid" aria-labelledby="repair-select-title">
          <div className="row repair-select-head">
            <div>
              <h3 id="repair-select-title">Escolher itens para reparar</h3>
              <p className="small muted">Marque só os itens deste lote. A confirmação mostra cada item e o custo; cancelar não altera nada. Até {REPAIR_BATCH_MAX} por vez.</p>
            </div>
            <div className="row">
              <button type="button" onClick={() => setSelectedIds(batch.map((c) => c.id))}>Selecionar os {batch.length} listados</button>
              <button type="button" className="ghost" disabled={!selectedIds.length} onClick={() => setSelectedIds([])}>Limpar seleção</button>
            </div>
          </div>
          <ul className="repair-select-list">
            {batch.map((c) => {
              const checked = selectedIds.includes(c.id);
              return <li key={c.id}>
                <label className="repair-select-option">
                  <input type="checkbox" checked={checked} disabled={!checked && selectedIds.length >= REPAIR_BATCH_MAX}
                    onChange={(event) => setSelectedIds((ids) => event.target.checked ? [...ids, c.id] : ids.filter((id) => id !== c.id))} />
                  <span><b>{name(c)}</b><small>{c.durability}/{c.durability_max} · {cost(c)} Fragmentos{c.in_deck ? " · em deck" : ""}</small></span>
                </label>
              </li>;
            })}
          </ul>
          <div className="row repair-select-submit">
            <span className={`small ${selectedCost > me.fragments ? "bad" : "muted"}`} aria-live="polite">
              {selected.length} {selected.length === 1 ? "item" : "itens"} · {selectedCost} Fragmentos selecionados
              {selectedCost > me.fragments ? ` · faltam ${selectedCost - me.fragments}` : ` · saldo ${me.fragments}`}
            </span>
            <button type="button" className="primary" disabled={!selected.length || selectedCost > me.fragments}
              onClick={() => repairMany(selected, "Reparar itens escolhidos")}>
              Reparar seleção · <Frags value={selectedCost} />
            </button>
          </div>
          {real.length > batch.length && <p className="small muted">Há mais itens desgastados; este lote mostra os primeiros {REPAIR_BATCH_MAX} na ordem de reparo.</p>}
        </section>
      )}
      <div className="row">
        <button type="button" className="ghost" aria-pressed={onlyFavorites} onClick={() => setOnlyFavorites(!onlyFavorites)}>
          Só favoritas
        </button>
      </div>
      {visible.length
        ? <DeckSections mine={mine} rest={rest} render={row} restOpen={onlyFavorites || !mine.length} />
        : <EmptyState icon="shield-ok" text="Nenhum item favorito desgastado." />}
      <CardPicker open={!!target} onClose={() => setTarget(null)} cat={cat} cards={fodder}
        title={target ? `Queimar para reparar ${name(target)}` : ""}
        reason={(f) => `${f.forged ? "cópia forjada · " : ""}doa ${f.durability} → fica ${Math.min(target.durability_max, target.durability + f.durability)}/${target.durability_max}`}
        onPick={burn} />
    </section>
  );
}
