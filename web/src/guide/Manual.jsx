import { useEffect, useMemo, useRef, useState } from "react";
import { api } from "../api.js";
import { fill, glossaryFor, search, sectionsFor, withExample } from "./manual.js";
import "./manual.css";

// Manual do jogo na lateral do Guia (PLAN-DOTA86-016, SPEC-DOTA86-014 MAN1): índice, busca sem acento, seções com
// os números do motor (GET /api/manual) e glossário. `section` abre já na seção (âncora #/guia/manual/<id> ou o "?"
// das telas, MAN2); `nonce` repete a ida quando a mesma seção é pedida de novo.
let cache = null;
const load = () => (cache ??= api("manual").then((r) => withExample(r.numbers)).catch((e) => { cache = null; throw e; }));

const SCREEN = { pve: "Modo Carreira", decks: "Decks", colecao: "Coleção", loja: "Loja", combate: "Oficina",
  pvp: "Competitivo", marizetes: "Dotinha+ e Marizetes", elenco: "Elenco" };

export default function Manual({ ctx, section, nonce, onClose }) {
  const [n, setN] = useState(null);
  const [error, setError] = useState("");
  const [q, setQ] = useState("");
  const root = useRef(null);

  useEffect(() => { load().then(setN).catch((e) => setError(e.message)); }, []);
  const shown = useMemo(() => (n ? new Set(search(q, n)) : new Set()), [q, n]);
  const terms = useMemo(() => {
    const t = q.trim().normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
    return glossaryFor(n).filter(([term, sec, def]) => !t || shown.has(sec)
      || `${term} ${def}`.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().includes(t));
  }, [q, shown, n]);

  const goTo = (id) => {
    const el = root.current?.querySelector(`#manual-${id}`);
    if (!el) return;
    el.scrollIntoView({ block: "start" });
    el.querySelector("h3")?.focus({ preventScroll: true });
  };
  // abrir já numa seção (ou de novo na mesma)
  useEffect(() => {
    if (!n || !section) return;
    setQ("");
    requestAnimationFrame(() => goTo(section));
  }, [n, section, nonce]); // eslint-disable-line react-hooks/exhaustive-deps

  if (error) return <div className="error" role="alert">{error}</div>;
  if (!n) return <p className="muted">Carregando o Manual…</p>;
  const f = (t) => fill(t, n);
  const sections = sectionsFor(n);
  const visible = sections.filter((s) => shown.has(s.id));
  return (
    <div className="grid manual" ref={root}>
      <p className="small muted" style={{ margin: 0 }}>
        Como o jogo funciona, com os números de verdade. Eles mudam junto com o jogo.
      </p>
      <label className="field">
        <span>Buscar no Manual</span>
        <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="ex.: Forja, trono, potencial" />
      </label>
      {!q && (
        <nav aria-label="Seções do Manual">
          <ul className="manual-index">
            {sections.map((s) => <li key={s.id}><button type="button" className="ghost small" onClick={() => goTo(s.id)}>{s.title}</button></li>)}
            <li><button type="button" className="ghost small" onClick={() => goTo("glossario")}>Glossário</button></li>
          </ul>
        </nav>
      )}
      {q && (
        <p className="small muted" role="status" style={{ margin: 0 }}>
          {visible.length ? `${visible.length} seção(ões) com "${q}"` : `Nada com "${q}" no Manual.`}
        </p>
      )}
      {visible.map((s) => (
        <section key={s.id} id={`manual-${s.id}`} className="manual-section" aria-labelledby={`manual-${s.id}-t`}>
          <h3 id={`manual-${s.id}-t`} tabIndex={-1}>{s.title}</h3>
          {s.blocks.map((b, i) => (typeof b === "string" ? <p key={i}>{f(b)}</p>
            : b.h ? <h4 key={i}>{b.h}</h4>
              : <ul key={i}>{b.list.map((x, j) => <li key={j}>{f(x)}</li>)}</ul>))}
          {s.screen && SCREEN[s.screen] && (
            <a className="small" href={`#/${s.screen}`} onClick={() => {
              // abaixo de 1600 px a lateral cobre a tela: fecha para a página aparecer
              if (onClose && window.matchMedia("(max-width: 1599px)").matches) onClose();
            }}>Ver na tela: {s.screen === "marizetes" && n?.diamonds_only ? "Dotinha+" : SCREEN[s.screen]}</a>
          )}
        </section>
      ))}
      {terms.length > 0 && (
        <section id="manual-glossario" className="manual-section" aria-labelledby="manual-glossario-t">
          <h3 id="manual-glossario-t" tabIndex={-1}>Glossário</h3>
          <dl className="manual-glossary">
            {terms.map(([term, sec, def]) => (
              <div key={term}>
                <dt><button type="button" className="link" onClick={() => { setQ(""); requestAnimationFrame(() => goTo(sec)); }}>{term}</button></dt>
                <dd>{f(def)}</dd>
              </div>
            ))}
          </dl>
        </section>
      )}
    </div>
  );
}
