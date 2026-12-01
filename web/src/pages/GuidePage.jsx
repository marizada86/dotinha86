import { Glyph } from "../Icons.jsx";
import { useGuideProgress } from "../guide/Guide.jsx";
import { CHAPTERS } from "../guide/tasks.js";
import { Skeleton } from "../ui.jsx";

// Guia do jogador (PLAN-DOTA86-010 §1.1, SPEC-DOTA86-011 G2). O "Feita" vem do servidor (GT4);
// a ordem é recomendada, não obrigatória: toda tarefa pode ser mostrada a qualquer momento.
const STATUS = {
  done: ["Feita", "shield-ok", "ok"],
  now: ["Agora", "swords", "now"],
  open: ["Disponível", "pos", ""],
};

export default function GuidePage({ ctx }) {
  const { progress } = useGuideProgress();
  if (!progress) return <div className="grid"><h1>Guia</h1><Skeleton lines={8} /></div>;
  const { done, next, count } = progress;
  return (
    <div className="grid guide-page">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h1 style={{ margin: 0 }}>Guia</h1>
        <span className="seal ghost" data-guide="guia.count">{count.done}/{count.total} feitas</span>
      </div>
      <p className="muted" style={{ margin: 0 }}>
        Comece pelo caminho do colecionável e siga para a Missão 1. A ordem é uma sugestão: qualquer tarefa pode ser vista
        de novo com "Mostrar como".
      </p>
      {CHAPTERS.map((ch, n) => {
        const c = progress.chapters.find((x) => x.id === ch.id);
        return (
          <section key={ch.id} className="panel grid" data-guide={n === 0 ? "guia.chapter" : undefined}>
            <div className="row" style={{ justifyContent: "space-between" }}>
              <h2 style={{ margin: 0, fontSize: 18 }}>Capítulo {n + 1} · {ch.title}</h2>
              <span className="small muted">{c?.done ?? 0}/{c?.total ?? ch.tasks.length}</span>
            </div>
            <ol className="guide-tasks">
              {ch.tasks.map((t) => {
                const st = done[t.id] ? "done" : t.id === next ? "now" : "open";
                const [label, icon, cls] = STATUS[st];
                return (
                  <li key={t.id} className={`guide-task ${st}`} data-guide-task={t.id}>
                    <span className={`guide-status ${cls}`}><Glyph id={icon} size={14} /> {label}</span>
                    <div className="guide-task-body">
                      <b>{t.title}</b>
                      <span className="small muted">{t.why}</span>
                    </div>
                    <button type="button" className={st === "now" ? "primary" : ""} data-guide={st === "now" ? "guia.show" : undefined}
                      onClick={() => ctx.guide.start(t.id)}>Mostrar como</button>
                  </li>
                );
              })}
            </ol>
          </section>
        );
      })}
    </div>
  );
}
