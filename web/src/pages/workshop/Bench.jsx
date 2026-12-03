import { useEffect, useState } from "react";
import { api } from "../../api.js";
import { Glyph } from "../../Icons.jsx";
import { Skeleton } from "../../ui.jsx";
import { SURE_GROUPS, setSureOff, sureOff } from "../../sure.js";

// Bancada (PLAN-DOTA86-028 B-003): Melhorias de conveniência. Pede uso (feito à mão) e custa Fragmentos; permanente.
// Quais rotinas o jogador quer sem confirmação. Começa tudo desligado.
function SureOptions({ player }) {
  const [off, setOff] = useState(() => sureOff(player));
  const toggle = (g) => {
    const next = new Set(off);
    next.has(g) ? next.delete(g) : next.add(g);
    setSureOff(player, next);
    setOff(next);
  };
  return (
    <fieldset className="grid" style={{ gap: 4, border: 0, padding: 0, margin: 0 }}>
      <legend className="small muted">Fazer sem pedir confirmação (vale neste aparelho):</legend>
      {SURE_GROUPS.map(([g, label]) => (
        <label key={g} className="small row" style={{ textTransform: "none", minHeight: 40 }}>
          <input type="checkbox" checked={off.has(g)} onChange={() => toggle(g)} /> {label}
        </label>
      ))}
    </fieldset>
  );
}

export default function Bench({ ctx, run }) {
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
        const why = left > 0 ? `faltam ${left} ${x.need.unit}` : short > 0 ? `faltam ${short} Fragmentos` : "";
        return (
          <div className="grid" key={x.id} style={{ gap: 6 }}>
            <h3 style={{ margin: 0 }}>{x.name}</h3>
            <p style={{ margin: 0 }}>{x.description}</p>
            {x.owned ? <p className="ok" style={{ margin: 0 }}><Glyph id="shield-ok" size={16} /> Liberada</p> : (
              <>
                <label className="small" style={{ textTransform: "none" }}>{x.need.unit}: {x.need.have} de {x.need.count}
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
            {x.owned && x.id === "sure" && <SureOptions player={me.player} />}
          </div>
        );
      })}
    </section>
  );
}
