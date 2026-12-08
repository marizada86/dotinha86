import { useEffect, useState } from "react";
import { api } from "./api.js";
import { Glyph } from "./Icons.jsx";
import "./patch-notes.css";

// "O que mudou no último patch" no Início (PLAN-DOTA86-024 F0, §1.3). O texto vem de data/patch_notes.json, escrito em linguagem de
// jogador a cada pacote publicado. Enquanto o jogador não clicar "Entendi" o patch novo fica aberto com o selo NOVO; depois fica recolhido
// numa linha. Os anteriores ficam em "Patches anteriores". Qualquer falha de rede = nada na tela (o Início não depende disto).
const KIND = {
  novidade: ["Novidade", "new"],
  ajuste: ["Ajuste", "tweak"],
  correcao: ["Correção", "fix"],
  em_breve: ["Em breve", "soon"],
};
const ORDER = ["novidade", "ajuste", "correcao", "em_breve"];
export const fmtDate = (d) => { const t = new Date(`${d}T12:00:00`); return Number.isNaN(+t) ? d : t.toLocaleDateString("pt-BR"); };

// usado também pela página Log (#/log)
export function Items({ patch }) {
  return (
    <div className="patch-items">
      {ORDER.map((k) => {
        const rows = patch.items.filter((i) => i.kind === k);
        if (!rows.length) return null;
        return (
          <div key={k} className="patch-group">
            <span className={`patch-kind ${KIND[k][1]}`}>{KIND[k][0]}</span>
            <ul>{rows.map((r, n) => <li key={n}>{r.text}</li>)}</ul>
          </div>
        );
      })}
    </div>
  );
}

export default function PatchNotes({ onUnread }) {
  const [st, setSt] = useState(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => { api("patch-notes").then(setSt).catch(() => {}); }, []);
  const unseen = st?.unseen;
  useEffect(() => { if (unseen != null) onUnread?.(Boolean(unseen)); }, [unseen]); // eslint-disable-line react-hooks/exhaustive-deps
  if (!st || !st.patches.length) return null;

  const [latest, ...older] = st.patches;
  const seen = async () => {
    setBusy(true);
    try { setSt(await api("patch-notes", { seen: st.latest })); } catch { /* tenta de novo no próximo clique */ }
    setBusy(false);
  };
  return (
    <section className={`panel patch-notes ${st.unseen ? "unseen" : ""}`} data-guide="inicio.patch" aria-label="O que mudou no último patch">
      <details open={st.unseen}>
        <summary>
          <Glyph id="anvil" size={16} /> <b>O que mudou no último patch</b>
          {st.unseen && <span className="tag warn">novo</span>}
          <span className="small muted"> · {latest.title} · {fmtDate(latest.date)}</span>
        </summary>
        <Items patch={latest} />
        {st.unseen && (
          <div className="row patch-ack">
            <button type="button" className="primary small" disabled={busy} onClick={seen}>Entendi</button>
          </div>
        )}
        {older.length > 0 && (
          <details className="patch-older">
            <summary className="small">Patches anteriores ({older.length})</summary>
            {older.map((p) => (
              <article key={p.version}>
                <h4>{p.title} <span className="small muted">· {fmtDate(p.date)}</span></h4>
                <Items patch={p} />
              </article>
            ))}
          </details>
        )}
      </details>
      {/* fora do <details>: o caminho para o Log continua à vista com o card recolhido */}
      <a className="small patch-log-link" href="#/log">Ver o Log completo</a>
    </section>
  );
}
