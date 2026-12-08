import { useEffect, useId, useRef, useState } from "react";
import { api } from "./api.js";
import { closeOnBackdrop } from "./ui.jsx";

// Escolha e troca do nick (PLAN-DOTA86-022 N1). `required`: 1º acesso de uma conta Marizverso, sem como fechar sem escolher.
// O nick é o único nome que os outros jogadores veem (ranking, Arena, defesas). O e-mail da conta nunca aparece.
const RULES = "3 a 16 caracteres: letras sem acento, números, _ e -.";
const fmt = (iso) => new Date(iso).toLocaleDateString("pt-BR");

export default function NickDialog({ ctx, required = false, onClose }) {
  const { me, refresh, notify } = ctx;
  const ref = useRef(null);
  const id = useId();
  const [nick, setNick] = useState(required ? "" : me.nick ?? "");
  const [check, setCheck] = useState({ kind: "idle", text: "" });     // idle | wait | ok | bad
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const locked = !required && !!me.nick_next_change && new Date(me.nick_next_change) > new Date();
  const same = nick.trim() === (me.nick ?? "");

  useEffect(() => { ref.current?.showModal(); }, []);

  // confere o formato e se está livre, 350 ms depois de parar de digitar (a resposta mais antiga é descartada)
  useEffect(() => {
    const v = nick.trim();
    if (!v || same || locked) { setCheck({ kind: "idle", text: "" }); return undefined; }
    setCheck({ kind: "wait", text: "Conferindo…" });
    let dead = false;
    const h = setTimeout(async () => {
      try {
        const r = await api(`nick/check?nick=${encodeURIComponent(v)}`);
        if (!dead) setCheck(r.ok ? { kind: "ok", text: "Disponível." } : { kind: "bad", text: r.reason });
      } catch (e) { if (!dead) setCheck({ kind: "bad", text: e.message }); }
    }, 350);
    return () => { dead = true; clearTimeout(h); };
  }, [nick, same, locked]);

  const submit = async (e) => {
    e.preventDefault();
    if (saving || locked || same || check.kind === "bad") return;
    setSaving(true);
    setError("");
    try {
      const r = await api("nick", { nick: nick.trim() });
      notify(`Nick salvo: ${r.nick}`);
      await refresh();
      onClose?.();
    } catch (err) { setError(err.message); } finally { setSaving(false); }
  };

  return (
    <dialog ref={ref} className="modal nick-dialog" aria-labelledby={`${id}-t`} aria-describedby={`${id}-d`}
      onCancel={(e) => { e.preventDefault(); if (!required) onClose?.(); }}
      onClick={required ? undefined : closeOnBackdrop(() => onClose?.())}>
      <form onSubmit={submit} className="grid" style={{ gap: 10 }}>
        <h2 id={`${id}-t`} style={{ margin: 0 }}>{required ? "Escolha seu nick" : "Trocar o nick"}</h2>
        <p id={`${id}-d`} className="small muted" style={{ margin: 0 }}>
          É o nome que os outros jogadores veem no ranking e no Competitivo. O e-mail da sua conta nunca aparece.
          {!required && " Depois de trocar, só dá para trocar de novo em 30 dias."}
        </p>
        <label className="small" htmlFor={`${id}-i`}>Nick</label>
        <input id={`${id}-i`} value={nick} maxLength={16} autoComplete="off" autoCapitalize="off" spellCheck={false} autoFocus
          placeholder="ex.: Capitao86" onChange={(e) => setNick(e.target.value)} disabled={locked}
          aria-invalid={check.kind === "bad"} aria-describedby={`${id}-s`} />
        <p id={`${id}-s`} className={`small ${check.kind === "ok" ? "ok" : check.kind === "bad" ? "bad" : "muted"}`} style={{ margin: 0, minHeight: 18 }} aria-live="polite">
          {locked ? `Você trocou o nick há pouco. A próxima troca é em ${fmt(me.nick_next_change)}.` : check.text || RULES}
        </p>
        {error && <div className="error" role="alert">{error}</div>}
        <div className="modal-actions" style={{ marginTop: 6 }}>
          {!required && <button type="button" className="ghost" onClick={() => onClose?.()}>Cancelar</button>}
          <button type="submit" className="primary" disabled={saving || locked || same || !nick.trim() || check.kind === "bad" || check.kind === "wait"}>
            {required ? "Confirmar nick" : "Salvar nick"}
          </button>
        </div>
      </form>
    </dialog>
  );
}
