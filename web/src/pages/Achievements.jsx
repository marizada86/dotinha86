import { useEffect, useState } from "react";
import { RARITY_LABEL, api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { TitleTag } from "../Title.jsx";
import { Skeleton } from "../ui.jsx";

// Conquistas e títulos (PLAN-DOTA86-013 §3, D8–D11). Conquista dá só título e nunca se perde; secreta mostra
// "???" até ser desbloqueada. O título escolhido aparece ao lado do nome na Arena e no topo.
export default function Achievements({ ctx }) {
  const [st, setSt] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const load = () => api("achievements").then(setSt).catch((e) => setError(e.message));
  useEffect(() => {
    load();
    api("achievements", { seen: "all" }).then(() => ctx.refresh(), () => {});    // avisos vistos
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const choose = async (id) => {
    setBusy(true);
    setError("");
    try {
      const r = await api("title", { achievement: id });
      ctx.notify(r.title ? `Título em uso: ${r.title.text}` : "Sem título");
      await Promise.all([load(), ctx.refresh()]);
    } catch (e) { setError(e.message); }
    setBusy(false);
  };

  if (!st) return <div className="grid"><h1>Conquistas</h1>{error ? <div className="error">{error}</div> : <Skeleton lines={8} />}</div>;
  const current = st.title?.id;
  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h1 style={{ margin: 0 }}>Conquistas</h1>
        <span className="seal ghost">{st.count.done}/{st.count.total} desbloqueadas</span>
      </div>
      <section className="panel row" data-guide="conquistas.title" style={{ gap: 10 }}>
        <span className="small muted">Título em uso:</span>
        {st.title ? <TitleTag title={st.title} /> : <span className="small">nenhum</span>}
        <span className="spacer" />
        {st.title && <button type="button" className="ghost small" disabled={busy} onClick={() => choose(null)}>Tirar título</button>}
      </section>
      <p className="muted" style={{ margin: 0 }}>
        Cada conquista dá um título para usar na conta. Ele aparece ao lado do seu nome na Arena PvP. Conquistas nunca se
        perdem e não dão moedas.
      </p>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      <div className="grid" data-guide="conquistas.list">
        {st.categories.map((c) => (
          <section key={c.id} className="grid" style={{ gap: 8 }}>
            <h2 style={{ margin: 0, fontSize: 18 }}>{c.label}</h2>
            <div className="ach-grid">
              {c.items.map((a) => {
                const done = Boolean(a.unlocked_at);
                const pg = a.progress;
                return (
                  <article key={a.id} className={`ach r-${a.title_rarity} ${done ? "done" : "locked"}`}>
                    <div className="ach-head">
                      <Glyph id={done ? "throne" : "chest"} size={18} />
                      <b>{a.name}</b>
                      <span className={`ach-state ${done ? "ok" : ""}`}>
                        {done ? <><Glyph id="shield-ok" size={12} /> Desbloqueada</> : "Bloqueada"}
                      </span>
                    </div>
                    <span className="small">{a.condition}</span>
                    {!done && pg && pg.target > 1 && (
                      <>
                        <div className="ach-bar" role="progressbar" aria-valuemin={0} aria-valuemax={pg.target} aria-valuenow={pg.value}
                          aria-label={`Progresso de ${a.name}`}>
                          <span style={{ width: `${Math.min(100, (100 * pg.value) / pg.target)}%` }} />
                        </div>
                        <span className="small muted">{Math.floor(pg.value)}/{pg.target}</span>
                      </>
                    )}
                    <div className="ach-foot">
                      {a.title
                        ? <span className="small muted">Título: <TitleTag title={{ text: a.title, rarity: a.title_rarity }} small /></span>
                        : <span className="small muted">Título secreto · {RARITY_LABEL[a.title_rarity]}</span>}
                      {done && (current === a.id
                        ? <span className="tag">em uso</span>
                        : <button type="button" className="small" disabled={busy} onClick={() => choose(a.id)}>Usar título</button>)}
                    </div>
                  </article>
                );
              })}
            </div>
          </section>
        ))}
      </div>
    </div>
  );
}
