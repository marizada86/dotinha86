import { useEffect, useRef, useState } from "react";
import { KIND_LABEL, cardInfo } from "./api.js";
import { percent, votesText, when } from "./community.js";
import "./community.css";

// Uma votação (PLAN-DOTA86-068). Título, texto e opções são sempre texto (o React escapa).
// `onVote(optionId)` ausente = só leitura (encerrada, cancelada, prévia do painel ou conta que não vota).
export default function PollCard({ poll, cat, onVote, busy }) {
  const [zoom, setZoom] = useState(null);
  const shown = poll.total != null;
  const status = poll.state === "open" ? `Encerra em ${when(poll.closes)}`
    : poll.state === "closed" ? `Encerrada em ${when(poll.closes)}`
      : poll.state === "cancelled" ? "Cancelada" : "Rascunho";
  const result = (o) => shown && (
    <>
      <span className="poll-bar" aria-hidden="true"><i style={{ width: `${percent(o.votes, poll.total)}%` }} /></span>
      <span className="small">{percent(o.votes, poll.total)}% · {votesText(o.votes)}</span>
    </>
  );
  return (
    <article className="panel poll" aria-label={poll.title}>
      <header>
        <h3>{poll.title}</h3>
        <p className="small muted">{status}{shown ? ` · ${votesText(poll.total)}` : ""}</p>
      </header>
      {poll.text && <p className="poll-text">{poll.text}</p>}
      {poll.state === "cancelled" && <p className="small">Motivo: {poll.cancel_reason}</p>}
      {poll.decision && <p className="poll-decision"><b>Decisão da equipe:</b> {poll.decision}</p>}

      {poll.kind === "text" ? (
        <ul className="poll-options">
          {poll.options.map((o) => {
            const mine = poll.mine === o.id;
            const body = <><span className="poll-label">{o.label}{mine && <span className="tag">seu voto</span>}</span>{result(o)}</>;
            return (
              <li key={o.id}>
                {onVote
                  ? <button type="button" className={`poll-option ${mine ? "mine" : ""}`} aria-pressed={mine}
                      disabled={busy} onClick={() => onVote(o.id)}>{body}</button>
                  : <div className={`poll-option ${mine ? "mine" : ""}`}>{body}</div>}
              </li>
            );
          })}
        </ul>
      ) : (
        <ul className="poll-images">
          {poll.options.map((o) => {
            const mine = poll.mine === o.id;
            return (
              <li key={o.id} className={`poll-image ${mine ? "mine" : ""}`}>
                {o.image
                  ? <button type="button" className="poll-picture" onClick={() => setZoom(o)} aria-label={`Ampliar: ${o.label}`}>
                      <Picture option={o} card={poll.card} cat={cat} />
                    </button>
                  : <p className="small muted">Sem imagem.</p>}
                <span className="poll-label">{o.label}{mine && <span className="tag">seu voto</span>}</span>
                {result(o)}
                {onVote && (
                  <button type="button" className={mine ? "" : "primary"} aria-pressed={mine} disabled={busy}
                    aria-label={`Votar em ${o.label}`} onClick={() => onVote(o.id)}>{mine ? "Votado" : "Votar"}</button>
                )}
              </li>
            );
          })}
        </ul>
      )}
      {poll.state === "open" && onVote && (
        <p className="small muted">
          {poll.mine ? "Você pode trocar o voto até o encerramento." : "A parcial aparece depois do seu voto."}
        </p>
      )}
      {zoom && <Zoom option={zoom} onClose={() => setZoom(null)} />}
    </article>
  );
}

// Com carta escolhida, a arte aparece na faixa da carta, com o mesmo corte do jogo.
function Picture({ option, card, cat }) {
  const def = card && cat?.[card.kind]?.[card.card_id];
  if (!def) return <img src={option.image} alt={option.alt} loading="lazy" decoding="async" />;
  const { name, required } = cardInfo(cat, card);
  return (
    <span className={`card m ${required} poll-frame`}>
      <span className="c-top"><span className="kind">{KIND_LABEL[card.kind]}</span></span>
      <span className="art-wrap"><span className="art"><img src={option.image} alt={option.alt} loading="lazy" decoding="async" /></span></span>
      <span className="name">{name}</span>
    </span>
  );
}

export function Zoom({ option, onClose }) {
  const ref = useRef(null);
  useEffect(() => { ref.current?.showModal(); }, []);
  return (
    <dialog ref={ref} className="modal poll-zoom" aria-label={option.label} onCancel={(e) => { e.preventDefault(); onClose(); }}>
      <h2>{option.label}</h2>
      <div className="modal-body"><img src={option.image} alt={option.alt} /></div>
      <div className="modal-actions"><button type="button" onClick={onClose}>Fechar</button></div>
    </dialog>
  );
}
