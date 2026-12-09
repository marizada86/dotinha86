import { useEffect, useMemo, useState } from "react";
import { RARITY_LABEL, api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { TitleTag } from "../Title.jsx";
import { Skeleton } from "../ui.jsx";
import HelpLink from "../guide/HelpLink.jsx";
import { GO_LABEL, PLAN, isNew, progressText, unlockedIds, upcoming, waitingFor } from "../achievementsPlan.js";

// Conquistas e títulos (PLAN-DOTA86-013 §3, D8–D11). Conquista dá só título e nunca se perde; secreta mostra
// "???" até ser desbloqueada. O título escolhido aparece ao lado do nome no Competitivo e no topo.
// PLAN-DOTA86-031 B-003: a tela abre no próximo passo ("Próximas", com o botão que leva até lá), o título se troca
// no alto, as feitas ficam em linha compacta com a data e as categorias viram filtro com contagem.
const NEXT_SHOWN = 6;
const WEEK = 7 * 24 * 60 * 60 * 1000;
const dateText = (iso) => new Date(iso).toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit", year: "numeric" });

// Última visita à tela, por conta, neste navegador: marca "Nova" no que foi desbloqueado depois dela.
const visitKey = (user) => `dota86:conquistas-vistas:${user}`;
function lastVisit(user) {
  try { return Number(window.localStorage.getItem(visitKey(user))) || Date.now() - WEEK; } catch { return Date.now() - WEEK; }
}

export default function Achievements({ ctx }) {
  const [st, setSt] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [view, setView] = useState("next");
  const [allNext, setAllNext] = useState(false);
  const [since] = useState(() => lastVisit(ctx.me.username));
  const load = () => api("achievements").then(setSt).catch((e) => setError(e.message));
  useEffect(() => {
    load();
    api("achievements", { seen: "all" }).then(() => ctx.refresh(), () => {});    // avisos vistos
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!st) return;
    try { window.localStorage.setItem(visitKey(ctx.me.username), String(Date.now())); } catch { /* sem armazenamento */ }
  }, [st]); // eslint-disable-line react-hooks/exhaustive-deps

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

  const items = useMemo(() => (st ? st.categories.flatMap((c) => c.items) : []), [st]);
  const next = useMemo(() => upcoming(items), [items]);
  const done = useMemo(() => unlockedIds(items), [items]);
  const earned = useMemo(() => items.filter((a) => a.unlocked_at)
    .sort((x, y) => Date.parse(y.unlocked_at) - Date.parse(x.unlocked_at)), [items]);

  const header = (
    <div className="row page-head"><h1 style={{ margin: 0 }}>Conquistas</h1><HelpLink ctx={ctx} place="conquistas" /></div>
  );
  if (!st) return <div className="grid">{header}{error ? <div className="error">{error}</div> : <Skeleton lines={8} />}</div>;
  const current = st.title?.id;
  const nameOf = (id) => items.find((a) => a.id === id)?.name ?? id;

  // raridade do título escrita, não só na cor (C7); o leitor de tela já a ouve no próprio título
  const rarity = (a) => <span className="ach-rar" aria-hidden="true">{RARITY_LABEL[a.title_rarity]}</span>;

  // bloqueada: condição, progresso com a unidade e o botão que leva ao lugar (ou o degrau que vem antes)
  const card = (a) => {
    const pg = a.progress;
    const text = progressText(a);
    const wait = waitingFor(a, done);
    const to = a.secret ? null : PLAN[a.id]?.to;
    return (
      <article key={a.id} className={`ach r-${a.title_rarity} locked`}>
        <div className="ach-head">
          <Glyph id="lock" size={18} />
          <b>{a.name}</b>
          <span className="ach-state">Bloqueada</span>
        </div>
        <span className="small">{a.condition}</span>
        {text && (
          <>
            <div className="ach-bar" role="progressbar" aria-valuemin={0} aria-valuemax={pg.target} aria-valuenow={Math.floor(pg.value)}
              aria-valuetext={text} aria-label={`Progresso de ${a.name}`}>
              <span style={{ width: `${Math.min(100, (100 * pg.value) / pg.target)}%` }} />
            </div>
            <span className="small muted">{text}</span>
          </>
        )}
        <div className="ach-foot">
          {a.title
            ? <span className="small muted">Título: <TitleTag title={{ text: a.title, rarity: a.title_rarity }} small /> {rarity(a)}</span>
            : <span className="small muted">Título secreto · {RARITY_LABEL[a.title_rarity]}</span>}
          {wait
            ? <span className="small muted">Depois de {nameOf(wait)}</span>
            : to && <button type="button" className="ach-go" aria-label={`${GO_LABEL[to]}: ${a.name}`} onClick={() => ctx.go(to)}>
                {GO_LABEL[to]} →
              </button>}
        </div>
      </article>
    );
  };

  const row = (a) => (
    <li key={a.id} className={`ach-row r-${a.title_rarity}`}>
      <Glyph id="trophy" size={16} />
      <span className="ach-row-name"><b>{a.name}</b>{isNew(a, since) && <span className="tag warn">Nova</span>}</span>
      <TitleTag title={{ text: a.title, rarity: a.title_rarity }} small />
      {rarity(a)}
      {current === a.id && <span className="tag ok">em uso</span>}
      <time className="small muted" dateTime={a.unlocked_at}>{dateText(a.unlocked_at)}</time>
    </li>
  );

  const section = (c) => {
    const open = c.items.filter((a) => !a.unlocked_at);
    const closed = c.items.filter((a) => a.unlocked_at);
    return (
      <section key={c.id} className="grid" style={{ gap: 8 }}>
        <h2 className="ach-title">{c.label} <span className="muted small">{closed.length}/{c.items.length}</span></h2>
        {closed.length > 0 && <ul className="ach-rows">{closed.map(row)}</ul>}
        {open.length > 0 && <div className="ach-grid">{open.map(card)}</div>}
      </section>
    );
  };

  const chips = [
    ["next", "Próximas", null],
    ["done", "Desbloqueadas", st.count.done],
    ["all", "Todas", st.count.total],
    ...st.categories.map((c) => [c.id, c.label, `${c.items.filter((a) => a.unlocked_at).length}/${c.items.length}`]),
  ];
  const category = st.categories.find((c) => c.id === view);
  const shownNext = allNext ? next : next.slice(0, NEXT_SHOWN);

  return (
    <div className="grid">
      {header}
      <section className="panel grid ach-top" data-guide="conquistas.title">
        <div className="ach-total">
          <b className="journey-heading"><Glyph id="shield-ok" size={20} /> {st.count.done} de {st.count.total} desbloqueadas</b>
          <div className="ach-bar" role="progressbar" aria-valuemin={0} aria-valuemax={st.count.total} aria-valuenow={st.count.done}
            aria-label="Conquistas desbloqueadas">
            <span style={{ width: `${(100 * st.count.done) / st.count.total}%` }} />
          </div>
        </div>
        <p style={{ margin: 0 }}>
          <span className="small muted">Como o seu nome aparece no Competitivo: </span>
          <b>{ctx.me.username || "seu nome"}</b> {st.title ? <TitleTag title={st.title} /> : <span className="small muted">(sem título)</span>}
        </p>
        {earned.length === 0
          ? <span className="small muted">Desbloqueie uma conquista para ganhar o primeiro título.</span>
          : <details className="ach-titles">
              <summary>Trocar título ({earned.length})</summary>
              <div className="chips" role="group" aria-label="Escolher o título em uso">
                <button type="button" className={`chip ${!current ? "on" : ""}`} aria-pressed={!current} disabled={busy}
                  onClick={() => current && choose(null)}>Sem título</button>
                {earned.map((a) => (
                  <button key={a.id} type="button" className={`chip ${current === a.id ? "on" : ""}`} aria-pressed={current === a.id}
                    disabled={busy} title={a.name} onClick={() => current !== a.id && choose(a.id)}>
                    <TitleTag title={{ text: a.title, rarity: a.title_rarity }} small />
                  </button>
                ))}
              </div>
              <p className="small muted">Cada conquista dá um título. Conquistas nunca se perdem e não dão moedas.</p>
            </details>}
      </section>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      <div className="chips" role="group" aria-label="Mostrar conquistas">
        {chips.map(([v, label, count]) => (
          <button key={v} type="button" className={`chip ${view === v ? "on" : ""}`} aria-pressed={view === v} onClick={() => setView(v)}>
            {label}{count != null && <span className="muted"> {count}</span>}
          </button>
        ))}
      </div>
      <div className="grid" data-guide="conquistas.list">
        {view === "next" && (next.length === 0
          ? <p className="muted">Nenhuma conquista a buscar agora: veja em Todas o que falta.</p>
          : <>
              <div className="ach-grid">{shownNext.map(card)}</div>
              {next.length > NEXT_SHOWN && (
                <button type="button" className="ach-more" aria-expanded={allNext} onClick={() => setAllNext(!allNext)}>
                  {allNext ? "Mostrar menos" : `Ver as outras ${next.length - NEXT_SHOWN}`}
                </button>
              )}
            </>)}
        {view === "done" && (earned.length === 0
          ? <p className="muted">Nenhuma conquista desbloqueada ainda.</p>
          : <ul className="ach-rows">{earned.map(row)}</ul>)}
        {view === "all" && st.categories.map(section)}
        {category && section(category)}
      </div>
    </div>
  );
}
