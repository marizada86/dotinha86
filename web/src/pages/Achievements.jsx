import { useEffect, useMemo, useState } from "react";
import { RARITY_LABEL, api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { TitleTag } from "../Title.jsx";
import { Skeleton } from "../ui.jsx";

// Conquistas e títulos (PLAN-DOTA86-013 §3, D8–D11). Conquista dá só título e nunca se perde; secreta mostra
// "???" até ser desbloqueada. O título escolhido aparece ao lado do nome na Arena e no topo.
// U4 (PLAN-DOTA86-022): filtro Todas · Próximas · Desbloqueadas e o bloco "Mais perto de desbloquear" (maior progresso primeiro).
const ratio = (a) => (a.progress && a.progress.target > 0 ? Math.min(1, a.progress.value / a.progress.target) : 0);
const VIEWS = [["all", "Todas"], ["next", "Próximas"], ["done", "Desbloqueadas"]];

export default function Achievements({ ctx }) {
  const [st, setSt] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [view, setView] = useState("all");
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

  const near = useMemo(() => (st ? st.categories.flatMap((c) => c.items)
    .filter((a) => !a.unlocked_at && a.progress && a.progress.target > 1 && a.progress.value > 0)
    .sort((x, y) => ratio(y) - ratio(x)).slice(0, 4) : []), [st]);

  if (!st) return <div className="grid"><h1>Conquistas</h1>{error ? <div className="error">{error}</div> : <Skeleton lines={8} />}</div>;
  const current = st.title?.id;

  const article = (a) => {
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
  };

  // categorias já filtradas; em "Próximas" as bloqueadas vêm do maior progresso para o menor
  const cats = st.categories.map((c) => {
    let items = c.items;
    if (view === "next") items = items.filter((a) => !a.unlocked_at).sort((x, y) => ratio(y) - ratio(x));
    if (view === "done") items = items.filter((a) => a.unlocked_at);
    return { ...c, items };
  }).filter((c) => c.items.length);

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
      <div className="chips" role="group" aria-label="Mostrar conquistas">
        {VIEWS.map(([v, l]) => (
          <button key={v} type="button" className={`chip ${view === v ? "on" : ""}`} aria-pressed={view === v} onClick={() => setView(v)}>{l}</button>
        ))}
      </div>
      {view === "all" && near.length > 0 && (
        <section className="grid" style={{ gap: 8 }} data-guide="conquistas.near">
          <h2 style={{ margin: 0, fontSize: 18 }}>Mais perto de desbloquear</h2>
          <div className="ach-grid">{near.map(article)}</div>
        </section>
      )}
      <div className="grid" data-guide="conquistas.list">
        {cats.length === 0 && <p className="muted">{view === "done" ? "Nenhuma conquista desbloqueada ainda." : "Nenhuma conquista a desbloquear: você pegou todas."}</p>}
        {cats.map((c) => (
          <section key={c.id} className="grid" style={{ gap: 8 }}>
            <h2 style={{ margin: 0, fontSize: 18 }}>{c.label}</h2>
            <div className="ach-grid">{c.items.map(article)}</div>
          </section>
        ))}
      </div>
    </div>
  );
}
