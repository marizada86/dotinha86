import { useEffect, useRef, useState } from "react";
import Card from "../../Card.jsx";
import { RARITIES, RARITY_LABEL, api, cardInfo, levelCap, potential } from "../../api.js";
import { EmptyState } from "../../ui.jsx";
import PerkLock, { LockedPerkButton } from "./PerkLock.jsx";
import { DeckTag, Frags, WorkRow } from "./Row.jsx";
import { XpLoss, confirmXpLoss } from "./XpLoss.jsx";
import { trainedPairs } from "./fusionXp.js";

export const next = (r) => RARITIES[RARITIES.indexOf(r) + 1];

// O que a fusão muda de fato: teto de nível (pro-player), faixa de durabilidade (item; o servidor nunca deixa o
// resultado abaixo da maior das duas cópias) ou potencial (herói e time abaixo do requisito).
export function fusionGain(cat, a, b) {
  const to = next(a.rarity);
  const required = cardInfo(cat, a).required;
  if (a.kind === "pro") {
    const before = levelCap(a.rarity, required, cat.rules);
    const after = levelCap(to, required, cat.rules);
    return after > before ? `Teto de nível ${before} → ${after}` : `Teto de nível já é ${before}`;
  }
  const lines = [];
  const before = potential(a.rarity, required, cat.rules);
  const after = potential(to, required, cat.rules);
  if (after > before) lines.push(`Potencial ${Math.round(before * 100)}% → ${Math.round(after * 100)}%`);
  if (a.kind === "item") {
    const floor = Math.max(a.durability_max, b.durability_max);
    const [lo, hi] = cat.rules.rarity_durability_range[to];
    const min = Math.max(lo, Math.min(floor, hi));
    lines.push(`Durabilidade máxima ${floor} → ${min === hi ? hi : `${min} a ${hi}`}`);
  }
  return lines.join(" · ") || "Não muda o poder: o requisito já foi atingido";
}

// o mesmo ganho, com a durabilidade que de fato saiu no sorteio
function madeGain(cat, { a, b, made }) {
  if (a.kind !== "item") return fusionGain(cat, a, b);
  const before = potential(a.rarity, cardInfo(cat, a).required, cat.rules);
  const after = potential(made.rarity, cardInfo(cat, a).required, cat.rules);
  const floor = Math.max(a.durability_max, b.durability_max);
  const pot = after > before ? `Potencial ${Math.round(before * 100)}% → ${Math.round(after * 100)}% · ` : "";
  return `${pot}Durabilidade máxima ${made.durability_max === floor ? `segue ${floor}` : `${floor} → ${made.durability_max}`}`;
}

// O momento do resultado (PLAN-DOTA86-031 O6): a carta nova vira com o brilho da raridade, como na abertura de baú.
// Com movimento reduzido ela só aparece (regra global de animação).
export function FusionResult({ cat, results, onClose }) {
  const ref = useRef(null);
  // as cartas só entram com a janela já aberta: a foto precisa de tamanho para enquadrar o rosto ao carregar
  const [open, setOpen] = useState(false);
  useEffect(() => { if (!ref.current.open) ref.current.showModal(); setOpen(true); }, []);
  const one = results.length === 1;
  return (
    <dialog ref={ref} className="modal fusion-result" aria-labelledby="fusion-result-title" onClose={onClose}>
      <h2 id="fusion-result-title">{one ? "Fusão feita" : `${results.length} fusões feitas`}</h2>
      <ul className="fusion-made">
        {open && results.map((r) => (
          <li key={r.made.id}>
            <div className={`flip shown burst ${r.made.rarity}`}><Card cat={cat} card={r.made} /></div>
            <span className="small">{madeGain(cat, r)}</span>
          </li>
        ))}
      </ul>
      <div className="modal-actions">
        <button type="button" className="primary" onClick={() => ref.current.close()}>Continuar</button>
      </div>
    </dialog>
  );
}

// Fusão: "2 × Comum → 1 Rara"; as cartas, lado a lado, ficam em "Mais".
export default function Fusion({ ctx, pairs, run, places }) {
  const { me, cat, confirm } = ctx;
  const [results, setResults] = useState(null);               // [{ a, b, made }] da última fusão
  const reveal = results && <FusionResult cat={cat} results={results} onClose={() => setResults(null)} />;
  // `call` devolve a(s) carta(s) criada(s), na ordem dos pares pedidos
  const fuse = async (list, call, msg) => {
    let made = null;
    await run(async () => { made = [await call()].flat(); }, msg);
    if (made) setResults(made.map((m, i) => ({ a: list[i][0], b: list[i][1], made: m })));
  };
  if (!pairs.length) return <>{reveal}<section className="panel"><EmptyState icon="crystal" text="Nenhum par de cartas iguais fora dos decks. Duas cópias da mesma carta e raridade sobem um degrau." /></section></>;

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
      sure: trainedPairs(batch).length ? undefined : "fusoes", title: "Fundir em lote", confirmLabel: `Fundir ${batch.length} ${batch.length === 1 ? "par" : "pares"}`, danger: false, irreversible: true,
      body: (
        <>
          <ul className="small" style={{ margin: 0, paddingLeft: 18 }}>{lines.map(([k, n]) => <li key={k}>{n} × {k}</li>)}</ul>
          <p style={{ margin: "8px 0 0" }}>Custa <b>{spent} Fragmentos</b>. Se um par falhar, nada é cobrado.</p>
          <XpLoss cat={cat} pairs={batch} />
        </>
      ),
    });
    if (ok) await fuse(batch, () => api("combat/fuse-batch", { pairs: batch.map(([a, b]) => [a.id, b.id]) }), `${batch.length} ${batch.length === 1 ? "fusão feita" : "fusões feitas"}`);
  };

  // pares de uma carta que também está num deck vêm primeiro: é onde a raridade maior pesa
  const placeOf = (l) => places.byKey.get(`${l[0].kind}:${l[0].card_id}`);
  const ordered = pairs.slice().sort((x, y) => Number(Boolean(placeOf(y))) - Number(Boolean(placeOf(x))));

  return (
    <section className="panel grid wk">
      {reveal}
      <p className="small muted" style={{ margin: 0 }}>Duas cópias iguais (mesma carta e raridade, fora de deck e sem trava) viram uma cópia da raridade seguinte.</p>
      {all.length > 1 && (
        <div className="wk-batch">
          <span className="small">Dá para fundir <b>{all.length}</b> pares{all.length > me.prices.fuse_batch_max ? ` (até ${me.prices.fuse_batch_max} por vez)` : ""}.</span>
          <LockedPerkButton ctx={ctx} perk="fuse_batch"><button type="button" className="primary" data-guide="combate.fuse-batch" disabled={!me.perks?.includes("fuse_batch") || batch.length < 2} onClick={fuseAll}>
            Fundir em lote · {batch.length} {batch.length === 1 ? "par" : "pares"} · <Frags value={spent} />
          </button></LockedPerkButton>
          {!me.perks?.includes("fuse_batch") && <PerkLock names={["Prensa"]} />}
        </div>
      )}
      <ul className="wk-list">
        {ordered.map((l) => {
          const [a, b] = l;
          const to = next(a.rarity);
          const price = cost(a);
          const name = cardInfo(cat, a).name;
          return (
            <WorkRow key={a.id} cat={cat} card={a} name={name} tag={<DeckTag place={placeOf(l)} prefix="outra cópia " />}
              state={(
                <>
                  <span className="small">2 × {RARITY_LABEL[a.rarity]} → 1 <b>{RARITY_LABEL[to]}</b>{l.length > 2 ? ` · você tem ${l.length}` : ""}</span>
                  <span className="small muted">{fusionGain(cat, a, b)}</span>
                </>
              )}
              action={(
                <>
                  <button type="button" className="primary" data-guide="combate.fuse-action" disabled={me.fragments < price}
                    onClick={async () => {
                      if (await confirmXpLoss(ctx, l)) await fuse([l], () => api("combat/fuse", { a: a.id, b: b.id }), `${name} agora é ${RARITY_LABEL[to]}`);
                    }}>
                    Fundir · <Frags value={price} />
                  </button>
                  {me.fragments < price && <span className="small muted">faltam {price - me.fragments} Fragmentos</span>}
                </>
              )}
              more={(
                <div className="fusion">
                  <div className="fusion-in">
                    <Card cat={cat} card={a} />
                    <span className="op">+</span>
                    <Card cat={cat} card={b} />
                  </div>
                  <span className="op arrow" aria-hidden="true">→</span>
                  <div className="fusion-out">
                    <Card cat={cat} card={{ ...a, id: `fused-${a.id}`, rarity: to, in_deck: false }} />
                  </div>
                </div>
              )} />
          );
        })}
      </ul>
    </section>
  );
}
