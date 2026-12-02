import { useEffect, useState } from "react";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";

// Ferramentas da conta do playtester (PLAN-DOTA86-011 §5, SPEC-DOTA86-012 PT4): zerar os limites do dia e definir
// a etapa do circuito. Nenhuma credita moeda; toda ação vai para o Ledger (`playtest_reset`, `playtest_stage`).
export default function PlaytestTools({ ctx, active }) {
  const { refresh, notify, confirm } = ctx;
  const [circ, setCirc] = useState(null);
  const [stage, setStage] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const load = () => api("pve/circuits").then((c) => { setCirc(c); setStage(String(c.cleared)); }).catch((e) => setError(e.message));
  useEffect(() => { if (active) load(); }, [active]); // eslint-disable-line react-hooks/exhaustive-deps

  const act = async (body, done) => {
    setError("");
    setBusy(true);
    try { const r = await api("playtest/tools", body); notify(done(r)); await refresh(); await load(); } catch (e) { setError(e.message); } finally { setBusy(false); }
  };
  const reset = async () => {
    if (await confirm({ title: "Zerar os limites do dia?", body: "Baús, pacotes avulsos, baú grátis, Forja e partidas com recompensa cheia voltam a zero hoje. Nenhuma moeda é creditada.", confirmLabel: "Zerar limites" })) {
      act({ action: "reset_day" }, () => "Limites do dia zerados");
    }
  };
  const stages = circ ? circ.circuits.flatMap((c) => c.stages.map((s) => ({ ...s, circuit: c.name }))) : [];
  return (
    <div className="grid">
      <section className="panel pt-account" aria-labelledby="pt-tools-t">
        <h2 id="pt-tools-t" style={{ margin: 0 }}>Ferramentas da conta</h2>
        <p className="small muted" style={{ margin: 0 }}>
          Para testar lojas e etapas sem esperar o dia virar nem rejogar o circuito. Nada aqui credita Pontos ou
          Fragmentos, e cada uso fica registrado.
        </p>
        <div className="row">
          <button type="button" disabled={busy} onClick={reset}>Zerar limites do dia</button>
          <span className="small muted">baús, pacotes avulsos, baú grátis, Forja e recompensa cheia</span>
        </div>
        <div className="row">
          <label className="field">
            <span>Etapas vencidas no circuito</span>
            <select value={stage} onChange={(e) => setStage(e.target.value)} disabled={!circ}>
              <option value="0">Nenhuma (começa na etapa 1)</option>
              {stages.map((s) => <option key={s.stage} value={s.stage}>Até a etapa {s.stage} · {s.circuit} {s.index}/{s.of}</option>)}
            </select>
          </label>
          <button type="button" disabled={busy || !circ || Number(stage) === circ.cleared}
            onClick={() => act({ action: "set_stage", cleared: Number(stage) }, (r) => `Circuito: ${r.to} etapa(s) vencida(s) (antes ${r.from})`)}>
            Definir etapa
          </button>
          {circ && <span className="small muted">agora: {circ.cleared} de {circ.total}</span>}
        </div>
        <p className="small muted" style={{ margin: 0 }}>
          Definir a etapa não paga a 1ª vitória nem os baús das etapas puladas.
        </p>
        {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      </section>
    </div>
  );
}
