import { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { Items, fmtDate } from "../PatchNotes.jsx";
import { EmptyState, Skeleton } from "../ui.jsx";

// Log (PLAN-DOTA86-025 §13.6, M1): todas as notas de patch, na ordem em que o servidor entrega (a mais nova primeiro), com o
// mesmo texto e os mesmos selos do card "O que mudou" do Início. Só leitura: abrir o Log não marca o patch como visto.
export default function Log() {
  const [patches, setPatches] = useState(null);
  const [error, setError] = useState("");
  const load = useCallback(() => {
    setError("");
    api("patch-notes").then((st) => setPatches(st.patches)).catch((e) => setError(e.message));
  }, []);
  useEffect(() => { load(); }, [load]);

  return (
    <div className="grid log-page">
      <div>
        <h1>Log</h1>
        <p className="muted" style={{ margin: 0 }}>O que mudou no Dotinha86, do patch mais novo para o mais antigo. <a href="#/avisos">Ver os avisos</a></p>
      </div>
      {error && (
        <div className="error row" role="alert">
          <span>{error}</span>
          <button type="button" className="small" onClick={load}>Tentar de novo</button>
        </div>
      )}
      {!patches && !error && <Skeleton lines={8} />}
      {patches?.length === 0 && <EmptyState icon="anvil" text="Ainda não há nota de patch para mostrar." />}
      {patches?.map((p) => (
        <article key={p.version} className="panel log-patch" aria-labelledby={`log-${p.version}`}>
          <h2 id={`log-${p.version}`}><Glyph id="anvil" size={18} /> {p.title}</h2>
          <p className="small muted log-when">
            <time dateTime={p.date}>{fmtDate(p.date)}</time>
            {p.version !== p.date && <> · versão {p.version}</>}
          </p>
          <Items patch={p} />
        </article>
      ))}
    </div>
  );
}
