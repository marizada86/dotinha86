import { Glyph } from "./Icons.jsx";
import { TitleTag } from "./Title.jsx";

// Página trancada por conquista (pedido do dono, 2026-12-01): o Modo Carreira abre com "Primeiro deck"
// (PLAN-DOTA86-073 §9-B) e o Competitivo com "Pronto para a Arena". Mostra a conquista que abre a página e quanto falta, passo a passo (GET /api/me locks).
export function LockPanel({ lock, ctx, page, guide }) {
  return (
    <section className="panel lock-panel" data-guide={guide}>
      <h3 style={{ margin: 0 }}><Glyph id="alert" size={16} /> {page} trancado</h3>
      <p style={{ margin: 0 }}>
        Abre com a conquista <b>{lock.name}</b>: {lock.condition.replace(/ Destrava [^.]*\.$/, "")}
      </p>
      <div className="ach-bar" role="progressbar" aria-valuemin={0} aria-valuemax={lock.total} aria-valuenow={lock.done}
        aria-label={`Progresso da conquista ${lock.name}`}>
        <span style={{ width: `${(100 * lock.done) / lock.total}%` }} />
      </div>
      <ol className="lock-steps">
        {lock.steps.map((s) => (
          <li key={s.label} className={s.done ? "done" : ""}>
            <Glyph id={s.done ? "shield-ok" : "pos"} size={14} />
            <span className="grow">{s.label}</span>
            <span className="small">
              {s.done ? "feito"
                : s.target ? `${s.value}/${s.target}`
                : s.missing ? `faltam ${s.missing} ${s.missing === 1 ? "carta" : "cartas"}`
                : "falta"}
            </span>
          </li>
        ))}
      </ol>
      <span className="small muted">Falta{lock.total - lock.done === 1 ? "" : "m"} {lock.total - lock.done} de {lock.total} · título ao desbloquear: <TitleTag small title={{ text: lock.title, rarity: lock.title_rarity }} /></span>
      <div className="row">
        {lock.achievement === "primeiro-deck" && (ctx.me?.starter?.left > 0
          ? <button type="button" className="primary" onClick={() => ctx.go("loja")}>Abrir o pacote inicial</button>
          : <button type="button" className="primary" onClick={() => ctx.go("decks")}>Montar o time</button>)}
        <button type="button" className={lock.achievement === "primeiro-deck" ? undefined : "primary"} data-keeps-panel onClick={ctx.openGuide}>Ver o caminho no Guia</button>
        <button type="button" onClick={() => ctx.go("conquistas")}>Conquistas</button>
      </div>
    </section>
  );
}

export default function LockedPage({ ctx, lock, page, guide }) {
  return (
    <div className="grid">
      <h1>{page}</h1>
      <LockPanel lock={lock} ctx={ctx} page={page} guide={guide} />
    </div>
  );
}
