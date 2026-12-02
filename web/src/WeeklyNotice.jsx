import { useEffect, useRef, useState } from "react";
import { api } from "./api.js";
import { MarizeteIcon } from "./Marizete.jsx";
import { weeklyMessage } from "./weekly.js";

// Aviso da renovação semanal de Marizetes (SPEC-DOTA86-018). Uma consulta por carga de página; qualquer falha =
// nenhum aviso, e o jogo segue. Só "Entendi" marca como visto; Esc fecha sem marcar (volta na próxima carga).
export default function WeeklyNotice({ active, onSeen }) {
  const [notice, setNotice] = useState(null);
  const asked = useRef(false);
  const dialog = useRef(null);

  useEffect(() => {
    if (!active || asked.current) return;
    asked.current = true;
    api("wallet/weekly-reset").then((r) => { if (r?.pending) setNotice(r); }).catch(() => {});
  }, [active]);

  const open = Boolean(notice && active);
  useEffect(() => { if (open) dialog.current?.showModal(); }, [open]);

  if (!open) return null;
  const { headline, rest } = weeklyMessage(notice);
  const seen = async () => {
    const week = notice.week;
    dialog.current?.close();
    setNotice(null);
    try { await api("wallet/weekly-reset/ack", { week }); } catch { /* o aviso volta na próxima carga */ }
    onSeen?.();
  };
  return (
    <dialog ref={dialog} className="modal" aria-labelledby="weekly-title" aria-describedby="weekly-body"
      onCancel={(e) => { e.preventDefault(); dialog.current?.close(); setNotice(null); }}>
      <h2 id="weekly-title"><MarizeteIcon size={22} /> {headline}</h2>
      <div className="modal-body" id="weekly-body"><p>{rest}</p></div>
      <div className="modal-actions">
        <button type="button" className="primary" onClick={seen} autoFocus>Entendi</button>
      </div>
    </dialog>
  );
}
