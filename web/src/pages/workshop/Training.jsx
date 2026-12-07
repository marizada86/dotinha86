import { useState } from "react";
import { api } from "../../api.js";
import { Glyph } from "../../Icons.jsx";
import { TRAIN_STEPS, levelsUp } from "./plan.js";
import PerkLock, { LockedPerkButton } from "./PerkLock.jsx";

// Treino em grupo (SPEC-DOTA86-027): os pros de um deck de uma vez; quem passaria do limite do dia fica de fora.
// O treino de uma carta mora na janela da carta no Elenco (PLAN-DOTA86-066 B-006, pages/EvolveDialog.jsx).
export default function GroupTraining({ ctx, pros, decks, run }) {
  const { me, confirm } = ctx;
  const [deckId, setDeckId] = useState(null);
  const owned = !!me.perks?.includes("train_all");
  const deck = decks.find((d) => d.id === deckId) ?? decks[0];
  if (!deck) return null;
  const ids = new Set((deck.slots ?? []).map((s) => s.pro));
  const team = pros.filter((c) => ids.has(c.id));
  const fit = (f) => team.filter((c) => levelsUp(c) && (c.trained_today ?? 0) + f * me.prices.training_xp_per_fragment <= me.prices.daily_training_xp).length;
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
