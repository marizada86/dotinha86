import { useState } from "react";
import { api, cardInfo, levelCap } from "../../api.js";
import { Glyph } from "../../Icons.jsx";
import { EmptyState } from "../../ui.jsx";
import { TRAIN_STEPS, levelFromXp, xpToNext } from "./plan.js";
import PerkLock, { LockedPerkButton } from "./PerkLock.jsx";
import { DeckTag, WorkRow } from "./Row.jsx";

// Treino: 10 / 50 / 100 Fragmentos com a prévia "+300 XP → nv 7 (teto 15)", barra até o próximo nível e o motivo de
// cada opção desligada escrito na linha (PLAN-DOTA86-031 O5). Pro-player de deck vem primeiro.
// Treino em grupo (SPEC-DOTA86-027): os pros de um deck de uma vez; quem passaria do limite do dia fica de fora.
function GroupTraining({ ctx, pros, decks, run }) {
  const { me, confirm } = ctx;
  const [deckId, setDeckId] = useState(null);
  const owned = !!me.perks?.includes("train_all");
  const deck = decks.find((d) => d.id === deckId) ?? decks[0];
  if (!deck) return null;
  const ids = new Set((deck.slots ?? []).map((s) => s.pro));
  const team = pros.filter((c) => ids.has(c.id));
  const fit = (f) => team.filter((c) => (c.trained_today ?? 0) + f * me.prices.training_xp_per_fragment <= me.prices.daily_training_xp).length;
  const train = async (f, n) => {
    const ok = await confirm({ title: "Treinar o deck", confirmLabel: `Treinar por ${f * n} Fragmentos`,
      body: <p>{n} pro-players de <b>{deck.name}</b> ganham {f * me.prices.training_xp_per_fragment} XP cada. Custa <b>{f * n} Fragmentos</b>.</p> });
    if (ok) await run(() => api("combat/train-batch", { deck: deck.id, fragments: f, expected_cost: f * n }), `${n} pro-players treinados`);
  };
  return (
    <div className="wk-batch">
      {decks.length > 1 ? (
        <label className="small">Treinar o deck{" "}
          <select value={deck.id} onChange={(e) => setDeckId(Number(e.target.value))}>
            {decks.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
          </select>
        </label>
      ) : <span className="small">Treinar o deck <b>{deck.name}</b></span>}
      {!owned && me.vip_shop ? <LockedPerkButton ctx={ctx} perk="train_all" /> : TRAIN_STEPS.map((f) => {
        const n = fit(f);
        return (
          <button key={f} type="button" disabled={!owned || !n || me.fragments < f * n} onClick={() => train(f, n)}>
            {n || 0} × {f} <Glyph id="crystal" size={14} /><span className="sr-only"> Fragmentos</span>
          </button>
        );
      })}
      {!owned && <PerkLock names={["Treino em grupo"]} />}
    </div>
  );
}

export default function Training({ ctx, pros, run, places, decks }) {
  const { me, cat } = ctx;
  const step = cat.rules.xp_per_level_step;
  const max = cat.rules.max_level;
  const perFrag = me.prices.training_xp_per_fragment;
  const daily = me.prices.daily_training_xp;
  if (!pros.length) return <section className="panel"><EmptyState icon="swords" text="Nenhum pro-player na coleção." /></section>;
  const ordered = pros.slice().sort((x, y) => Number(y.in_deck) - Number(x.in_deck));

  return (
    <section className="panel grid wk">
      <p className="small muted" style={{ margin: 0 }}>
        1 Fragmento = {perFrag} XP, até {daily} XP por pro-player por dia. O nível usado no combate respeita o teto da raridade.
      </p>
      <GroupTraining ctx={ctx} pros={pros} decks={decks} run={run} />
      <ul className="wk-list">
        {ordered.map((c) => {
          const name = cardInfo(cat, c).name;
          const cap = levelCap(c.rarity, cardInfo(cat, c).required, cat.rules);
          const left = daily - (c.trained_today ?? 0);
          const bar = xpToNext(c, step, max);
          const blocked = (f) => (me.fragments < f ? "faltam Fragmentos" : f * perFrag > left ? `passa do limite de hoje (restam ${left} XP)` : "");
          const reasons = TRAIN_STEPS.reduce((m, f) => {
            const why = blocked(f);
            if (why) (m[why] ??= []).push(f);
            return m;
          }, {});
          return (
            <WorkRow key={c.id} cat={cat} card={c} name={name}
              tag={c.in_deck && <DeckTag place={places.byCard.get(c.id) ?? { deck: "um deck", pos: null }} />}
              state={(
                <>
                  <span className="small"><b>nv {c.level}</b> <span className="muted">· teto {cap}{c.level >= cap ? " (no teto)" : ""}</span></span>
                  <span className="bar xp" aria-hidden="true"><i style={{ width: bar ? `${Math.min(100, (100 * bar.have) / bar.need)}%` : "100%" }} /></span>
                  <span className="small muted">{bar ? `${bar.have}/${bar.need} XP para o nv ${c.level + 1}` : "nível máximo"} · hoje {c.trained_today ?? 0}/{daily} XP</span>
                </>
              )}
              action={(
                <>
                  <div className="train-opts" data-guide="combate.train-options">
                    {TRAIN_STEPS.map((f) => {
                      const xp = f * perFrag;
                      const lv = levelFromXp(c.xp + xp, step, max);
                      return (
                        <button key={f} type="button" disabled={!!blocked(f)}
                          onClick={() => run(() => api("combat/train", { card: c.id, fragments: f }), `+${xp} XP · ${name}`)}>
                          <span><span className="sr-only">Gastar </span>{f} <Glyph id="crystal" size={14} /><span className="sr-only"> Fragmentos</span></span>
                          <small>+{xp} XP → nv {lv}{lv > cap ? ` (teto ${cap})` : ""}</small>
                        </button>
                      );
                    })}
                  </div>
                  {Object.entries(reasons).map(([why, list]) => <span key={why} className="small muted">{list.length > 1 ? `${list.slice(0, -1).join(", ")} e ${list[list.length - 1]}` : list[0]}: {why}</span>)}
                </>
              )} />
          );
        })}
      </ul>
    </section>
  );
}
