import { useCallback, useEffect, useState } from "react";
import { KIND_LABEL, RARITY_LABEL, api } from "./api.js";
import { Glyph } from "./Icons.jsx";
import { Skeleton } from "./ui.jsx";
import { hourLabel, newRequestId, pts, wholePts } from "./sponsorship.js";
import "./sponsorship.css";

// Patrocínio (PLAN-DOTA86-064): no Elenco, `slim` (uma linha, resto recolhido; PLAN-DOTA86-066 U5); no Início, `compact` (valor, Resgatar e o atalho; PLAN-DOTA86-066 E4). Cartas de time e de pro-player rendem Pontos em 4 janelas por dia.
// O servidor calcula e paga; aqui só se mostra e se resgata. Só existe com o Patrocínio ligado (`me.sponsorship`).
export default function SponsorshipPanel({ ctx, compact = false, slim = false }) {
  const { me, refresh, notify } = ctx;
  const [state, setState] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const load = useCallback(() => api("sponsorship").then(setState).catch((e) => setError(e.message)), []);
  // recarrega quando a renda muda (fusão, carta nova)
  useEffect(() => { load(); }, [load, me.sponsorship?.daily_cp]);
  // quando a próxima janela cai, o botão aparece sozinho
  useEffect(() => {
    if (!state?.next_window_at) return undefined;
    const wait = new Date(state.next_window_at).getTime() - Date.now() + 1000;
    const t = setTimeout(() => { load(); refresh(); }, Math.max(1000, wait));
    return () => clearTimeout(t);
  }, [state?.next_window_at]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!me.sponsorship) return null;
  if (!state) return error ? <div className="error">{error}</div> : <Skeleton lines={2} />;

  const { pending } = state;
  const ready = pending.windows > 0;
  const claim = async () => {
    setBusy(true);
    setError("");
    try {
      const got = await api("sponsorship/claim", { request_id: newRequestId() });
      setState(got.state);
      notify(got.result.points > 0 ? `Patrocínio: +${wholePts(got.result.points)} Pontos` : "Patrocínio resgatado");
      await refresh();
    } catch (e) {
      setError(e.message);
      load();
    } finally { setBusy(false); }
  };

  const none = state.cards.length === 0;
  const lower = pending.rate_cp < state.rate_cp;
  const windowLine = (
    <p className="small muted sponsorship-line">
      {ready
        ? `${pending.windows} ${pending.windows === 1 ? "janela pronta" : "janelas prontas"} (guarda no máximo ${state.max_pending}).`
        : `Próxima janela às ${hourLabel(state.next_window_at)}.`}
      {lower && " Carta nova só passa a render no resgate seguinte."}
      {compact && <>{" "}<a href="#/elenco">Ver no Elenco</a></>}
    </p>
  );
  const table = !compact && !none && (
    <>
      <table className="sponsorship-table">
        <thead><tr><th scope="col">Carta</th><th scope="col">Cópias</th><th scope="col">Por dia</th></tr></thead>
        <tbody>
          {state.cards.map((c) => (
            <tr key={`${c.kind}:${c.rarity}`}>
              <th scope="row">{KIND_LABEL[c.kind]} · {RARITY_LABEL[c.rarity]}</th>
              <td>×{c.count}</td>
              <td>{pts(c.total_cp)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="small muted">
        Soma antes das faixas: {pts(state.rate_cp)} Pontos por dia; depois delas, {pts(state.daily_cp)}.
        Quanto mais cartas, menos cada uma nova acrescenta, mas sempre acrescenta algo.
        {" "}<a href="#/guia/manual/patrocinio">Saiba mais</a>
      </p>
    </>
  );
  return (
    <section className={`panel sponsorship${slim ? " slim" : ""}`} {...(compact ? {} : { "data-guide": "elenco.sponsorship" })} aria-labelledby="sponsorship-title">
      <div className="sponsorship-head">
        <div>
          <h3 id="sponsorship-title" style={{ margin: 0 }}>Patrocínio</h3>
          <p className="small muted" style={{ margin: 0 }}>
            {none ? "Cartas de time e de pro-player rendem Pontos sozinhas. Você ainda não tem nenhuma."
              : slim ? `${pts(state.daily_cp)} Pontos por dia`
              : `Suas cartas rendem ${pts(state.daily_cp)} Pontos por dia, em ${state.window_hours.length} janelas.`}
          </p>
        </div>
        <button type="button" className="primary" disabled={!ready || busy || state.locked} onClick={claim}
          title={state.locked ? "Contas de playtester não resgatam" : undefined}>
          <Glyph id="coin" size={16} /> {ready ? `Resgatar +${wholePts(pending.points)}` : "Nada para resgatar"}
        </button>
      </div>
      {error && <div className="error" role="alert">{error}</div>}
      {!slim && windowLine}
      {slim ? (
        <details className="sponsorship-more">
          <summary>Detalhes</summary>
          {windowLine}
          {table}
        </details>
      ) : table && (
        <details className="sponsorship-more">
          <summary>Cartas que rendem</summary>
          {table}
        </details>
      )}
    </section>
  );
}
