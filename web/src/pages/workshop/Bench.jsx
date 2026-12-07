import { useEffect, useState } from "react";
import { api } from "../../api.js";
import { MarizeteIcon } from "../../Marizete.jsx";
import PaidPerk, { usePaidPerk } from "./PaidPerk.jsx";
import { Glyph } from "../../Icons.jsx";
import { Skeleton } from "../../ui.jsx";
import { SURE_GROUPS, setSureOff, sureOff } from "../../sure.js";
import { DiamondBuy } from "../VipShop.jsx";

// Bancada (PLAN-DOTA86-028 B-003): Melhorias de conveniência, permanentes. Dois caminhos (PLAN-DOTA86-038): uso
// (feito à mão) e Fragmentos, ou 1 Marizete.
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

// Reparo automático: começa desligado; reserva e teto são do jogador.
function AutoRepairOptions({ ctx }) {
  const [cfg, setCfg] = useState(ctx.me.auto_repair);
  const save = async (next) => {
    try {
      setCfg(await api("perks/auto-repair", next));
      await ctx.refresh();
      ctx.notify(next.on ? "Reparo automático ligado" : "Reparo automático desligado");
    } catch (e) { ctx.notify(e.message, "error"); }
  };
  const num = (key, label) => (
    <label className="field"><span>{label}</span>
      <input type="number" min={0} max={100000} value={cfg[key]} onChange={(e) => setCfg({ ...cfg, [key]: Number(e.target.value) })} />
    </label>
  );
  return (
    <div className="row" style={{ alignItems: "flex-end" }}>
      <label className="small row" style={{ textTransform: "none", minHeight: 40 }}>
        <input type="checkbox" checked={cfg.on} onChange={(e) => save({ ...cfg, on: e.target.checked })} /> Ligado
      </label>
      {num("reserve", "Guardar ao menos")}
      {num("cap", "Teto por dia")}
      <button type="button" onClick={() => save(cfg)}>Salvar</button>
    </div>
  );
}

export default function Bench({ ctx, run }) {
  const { me, confirm } = ctx;
  const [perks, setPerks] = useState(null);
  const [vip, setVip] = useState([]);
  const [error, setError] = useState("");
  useEffect(() => { api("perks").then(setPerks, (e) => setError(e.message)); }, []);
  useEffect(() => {
    if (me.vip_shop) api("vip-shop").then((data) => setVip(data.offers ?? []), (e) => setError(e.message));
  }, [Boolean(me.vip_shop)]);
  const paid = usePaidPerk(ctx, setPerks);
  const buy = async (x) => {
    const ok = await confirm({ title: `Liberar ${x.name}`, confirmLabel: `Liberar por ${x.fragments} Fragmentos`,
      body: <p>{x.description} Custa <b>{x.fragments} Fragmentos</b> e vale para sempre nesta conta.</p> });
    if (ok) await run(async () => setPerks(await api("perks/buy", { id: x.id })), `Melhoria liberada: ${x.name}`);
  };
  if (!perks) return <section className="panel">{error ? <div className="error" role="alert">{error}</div> : <Skeleton lines={3} />}</section>;
  return (
    <section className="panel grid">
      <p className="small muted" style={{ margin: 0 }}>Melhorias facilitam a rotina e nunca dão poder de combate. Cada uma pede uso e custa Fragmentos
        {me.vip_shop ? ". Melhorias elegíveis também podem ser liberadas por 1 Diamante."
          : me.account === "marizverso" && perks.some((x) => x.marizetes) ? <>; se preferir, <MarizeteIcon size={14} /> 1 Marizete libera na hora.</> : "."}</p>
      {perks.map((x) => {
        const left = x.need.count - x.need.have;
        const short = x.fragments - me.fragments;
        const why = left > 0 ? `faltam ${left} ${x.need.unit}` : short > 0 ? `faltam ${short} Fragmentos` : "";
        const kit = vip.find((item) => item.pack && item.perks?.includes(x.id));
        const eligible = vip.find((item) => item.perk === x.id) ?? kit;
        return (
          <div className="grid" key={x.id} style={{ gap: 6 }}>
            <h3 style={{ margin: 0 }}>{x.name}</h3>
            {x.slots != null && <p className="small muted" style={{ margin: 0 }}>Você tem {x.slots} de {x.slots_max} vagas.</p>}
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
                {eligible && <DiamondBuy ctx={ctx} sku={eligible.sku}
                  label={kit ? `Desbloquear ${kit.label} por 1 Diamante` : "Desbloquear por 1 Diamante"}
                  onPurchase={async () => setPerks(await api("perks"))} />}
                {!eligible && (!me.vip_shop || vip.length > 0) && me.account === "marizverso" && x.marizetes &&
                  <PaidPerk perk={x} paid={paid} />}
              </>
            )}
            {x.owned && x.id === "sure" && <SureOptions player={me.player} />}
            {x.owned && x.id === "auto_repair" && <AutoRepairOptions ctx={ctx} />}
          </div>
        );
      })}
    </section>
  );
}
