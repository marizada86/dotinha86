import { REGION_NAMES } from "./careerRegion.js";

// Escolha e troca da região da Carreira. O avanço de cada uma fica guardado no servidor.
export default function RegionPicker({ regions, active, busy, onPick, onClose }) {
  return (
    <section className="panel grid pve-region-picker" aria-labelledby="region-title" data-guide={active ? undefined : "pve.region"}>
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h2 id="region-title" style={{ margin: 0 }}>{active ? "Trocar de região" : "Escolha a sua região"}</h2>
        {active && <button type="button" className="ghost small" onClick={onClose}>Fechar</button>}
      </div>
      <p className="small muted" style={{ margin: 0 }}>
        O Pro Net e o Campeonato Regional usam os times da região. Cada uma guarda o próprio avanço, e você pode trocar quando quiser.
        WEU e EEU disputam as mesmas eliminatórias europeias.
      </p>
      <div className="pve-regions">
        {regions.map((r) => (
          <button key={r.id} type="button" className={`pve-region${r.id === active ? " sel" : ""}`} aria-pressed={r.id === active}
            disabled={busy} onClick={() => onPick(r.id)}>
            <b>{r.id}</b>
            <span>{REGION_NAMES[r.id]}</span>
            <span className="small muted">
              {r.teams.join(", ")}
            </span>
            <span className="small">
              Pro Net {r.pro_net_cleared}/40{r.regional_cleared > 0 ? ` · Regional ${r.regional_cleared}/5` : ""}{r.id === active ? " · atual" : ""}
            </span>
          </button>
        ))}
      </div>
    </section>
  );
}
