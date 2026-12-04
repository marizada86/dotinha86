import { useEffect, useRef, useState } from "react";
import { api } from "./api.js";
import "./founder.css";

// Pacote Fundador (PLAN-DOTA86-033): faixa fixa no Início e na Loja e a modal do Pix. Só aparece quando o servidor manda
// `me.founder.offer` (janela aberta, ainda não é Fundador). O jogo não confirma pagamento: "Informar pagamento" só
// avisa o dono (SPEC-DOTA86-041).
const day = (iso) => iso.split("-").reverse().slice(0, 2).join("/");

export function FounderSeal({ founder }) {
  return founder ? <span className="founder-seal">Fundador</span> : null;
}

// `pinned`: dentro do quadro de Avisos do Início, como aviso fixado (sem "Entendi": não se dispensa).
export function FounderBanner({ ctx, pinned = false }) {
  const offer = ctx.me.founder?.offer;
  const [open, setOpen] = useState(false);
  if (!offer || (ctx.touring && !pinned)) return null;    // fixado não some nem no tour (SPEC-DOTA86-050)
  return (
    <>
      <section className="founder-banner" aria-label="Pacote Fundador">
        <p>{pinned && <span className="notice-kind evento">Fixado</span>} <b>Pacote Fundador</b> <span>R$ {offer.price} · até {day(offer.until)}</span></p>
        <button type="button" className="primary" data-keeps-panel onClick={() => setOpen(true)}>Adquirir</button>
      </section>
      {open && <FounderDialog offer={offer} nick={ctx.me.nick || ctx.me.username} refresh={ctx.refresh} onClose={() => setOpen(false)} />}
    </>
  );
}

function FounderDialog({ offer, nick, refresh, onClose }) {
  const ref = useRef(null);
  const [copied, setCopied] = useState("");
  useEffect(() => { ref.current?.showModal(); }, []);
  const copy = async (what, text) => {
    try { await navigator.clipboard.writeText(text); setCopied(`${what} copiado.`); }
    catch { setCopied("Não deu para copiar: selecione o texto e copie à mão."); }
  };
  const [sending, setSending] = useState(false);
  const [failed, setFailed] = useState("");
  const report = async () => {
    setSending(true);
    setFailed("");
    try { await api("founder/report", {}); await refresh(); } catch (e) { setFailed(e.message); }
    setSending(false);
  };
  const subject = encodeURIComponent(`Pacote Fundador - ${nick}`);
  return (
    <dialog ref={ref} className="modal founder-dialog" aria-labelledby="founder-title"
      onCancel={(e) => { e.preventDefault(); onClose(); }}>
      <h2 id="founder-title">Pacote Fundador · R$ {offer.price}</h2>
      <div className="modal-body">
        {offer.test && (
          <p className="founder-receipt"><b>Atenção: contas de playtester não recebem o Pacote Fundador.</b> Se você comprar,
            será apenas para ajudar o lançamento do Dotinha86.</p>
        )}
        {offer.test && <p className="small muted">O que o pacote traz para as outras contas:</p>}
        <ul>
          <li>Selo e título <b>Fundador</b>, permanentes.</li>
          <li><b>Dotinha+ por {offer.vip_days} dias</b>.</li>
          <li><b>Bancada completa</b>: as Melhorias de hoje, menos as vagas de deck. Sem poder de combate.</li>
        </ul>
        <p className="small muted">Compra única, uma por conta, até {day(offer.until)}. Não é assinatura.</p>
        <img className="founder-qr" src="/founder/pix-fundador.png" width="220" height="220" alt="QR Code do Pix do Pacote Fundador" />
        <p className="small">Recebedor: <b>{offer.receiver}</b>. Confira o nome e o valor no app do banco antes de pagar.</p>
        <label className="field"><span>Pix copia e cola</span>
          <textarea readOnly rows={3} value={offer.pix_code} onFocus={(e) => e.target.select()} /></label>
        <button type="button" className="small" onClick={() => copy("Código Pix", offer.pix_code)}>Copiar código Pix</button>
        <p className="founder-receipt">
          Depois de pagar, envie o recibo para <b>{offer.email}</b> com o seu nick: <b>{nick}</b>.
        </p>
        <div className="row">
          <button type="button" className="small" onClick={() => copy("E-mail", offer.email)}>Copiar e-mail</button>
          <a href={`mailto:${offer.email}?subject=${subject}`}>Escrever o e-mail</a>
        </div>
        {offer.reported ? (
          <p className="founder-reported" role="status">Aviso de pagamento enviado em {new Date(offer.reported).toLocaleDateString("pt-BR")}. Não esqueça de mandar o recibo por e-mail.</p>
        ) : (
          <button type="button" className="primary founder-report" disabled={sending} onClick={report}>
            {sending ? "Enviando..." : "Informar pagamento"}</button>
        )}
        {failed && <p className="small" role="alert">{failed}</p>}
        <p className="small muted">{offer.test ? "" : "A liberação é manual, em até 48 h. "}Reembolso em até 7 dias. Menor de idade só compra com o responsável.</p>
        <p className="small" role="status">{copied}</p>
      </div>
      <div className="modal-actions"><button type="button" onClick={onClose}>Fechar</button></div>
    </dialog>
  );
}
