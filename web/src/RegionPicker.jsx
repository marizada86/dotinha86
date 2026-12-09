import { useState } from "react";
import { REGION_NAMES } from "./careerRegion.js";
import worldMap from "./career-world-map.svg";
import "./region-picker.css";

// Percentuais no mesmo enquadramento do mapa; os rótulos europeus ficam afastados das âncoras.
const MAP_PINS = {
  NA: [20, 33],
  SA: [32, 66],
  WEU: [43, 30],
  EEU: [56, 20],
  CN: [77, 37],
  SEA: [79, 60],
};

// Escolha e troca da região da Carreira. O avanço de cada uma fica guardado no servidor.
export default function RegionPicker({ regions, active, busy, onPick, onClose }) {
  const [preview, setPreview] = useState(active);
  const shown = regions.find((region) => region.id === preview);

  return (
    <section className="panel grid pve-region-picker" aria-labelledby="region-title" data-guide={active ? undefined : "pve.region"}>
      <div className="row career-region-heading">
        <h2 id="region-title">{active ? "Trocar de região" : "Onde começa sua Carreira?"}</h2>
        {active && <button type="button" className="ghost small" onClick={onClose}>Fechar</button>}
      </div>
      <p className="small muted">
        Cada região tem seus próprios rivais no Pro Net e no Campeonato Regional. Seu progresso fica salvo em cada uma.
      </p>
      <div className="career-region-layout">
        <div className="career-region-options">
          <div className="career-region-map">
            <img src={worldMap} alt="" width="960" height="480" />
            <div className="career-region-pins" role="group" aria-label="Mapa de regiões">
              {regions.filter(({ id }) => MAP_PINS[id]).map(({ id }) => (
                <button
                  key={id}
                  type="button"
                  className="career-region-pin"
                  style={{ left: `${MAP_PINS[id][0]}%`, top: `${MAP_PINS[id][1]}%` }}
                  aria-label={id === active ? `${REGION_NAMES[id]}, região atual` : REGION_NAMES[id]}
                  aria-pressed={id === preview}
                  disabled={busy}
                  onClick={() => setPreview(id)}
                >{id}</button>
              ))}
            </div>
          </div>
          <div className="career-region-list" role="group" aria-label="Lista de regiões">
            {regions.map(({ id }) => (
              <button key={id} type="button" aria-pressed={id === preview} disabled={busy} onClick={() => setPreview(id)}>
                <span>{REGION_NAMES[id] ?? id}</span>
                {id === active && <small>Atual</small>}
              </button>
            ))}
          </div>
        </div>
        <div className="career-region-details">
          <div aria-live="polite" aria-atomic="true">
            {shown ? (
              <>
                <div className="career-region-detail-heading">
                  <h3><span className="career-region-sigil" aria-hidden="true" />{REGION_NAMES[shown.id] ?? shown.id}</h3>
                  {shown.id === active && <span className="career-region-current small">Região atual</span>}
                </div>
                <dl className="career-region-progress">
                  <div>
                    <dt>Pro Net</dt>
                    <dd className="career-region-progress-with-bar">
                      <span>{shown.pro_net_cleared}/40</span>
                      <progress aria-hidden="true" max={40} value={shown.pro_net_cleared} />
                    </dd>
                  </div>
                  {shown.regional_cleared > 0 && (
                    <div><dt>Campeonato Regional</dt><dd>{shown.regional_cleared}/5</dd></div>
                  )}
                </dl>
                <p className="career-region-teams"><strong>Times</strong> {shown.teams.join(", ")}</p>
                {["WEU", "EEU"].includes(shown.id) && (
                  <p className="small muted">Europa Ocidental e Europa Oriental disputam as mesmas eliminatórias europeias.</p>
                )}
              </>
            ) : (
              <div className="career-region-intro">
                <span className="career-region-sigil" aria-hidden="true" />
                <p>Explore as regiões e descubra quem você pode enfrentar no Pro Net.</p>
              </div>
            )}
          </div>
          {shown && shown.id !== active && (
            <button type="button" className="primary" disabled={busy} onClick={() => onPick(shown.id)}>
              {busy ? "Salvando…" : active ? "Viajar para esta região" : "Começar nesta região"}
            </button>
          )}
        </div>
      </div>
    </section>
  );
}
