import { useEffect, useRef, useState } from "react";
import { api, errorText, renewAccount } from "../../api.js";
import { MarizeteIcon } from "../../Marizete.jsx";

// Segundo caminho da Bancada (SPEC-DOTA86-051): orçamento da Central → confirmação → entrega pela fila. Nada é
// liberado aqui: a tela só acompanha a compra e recarrega a lista. Sempre confirma, com ou sem "Sim, tenho certeza".
const POLLS = 15;
const POLL_MS = 2000;
const FINAL = ["delivered", "void", "compensated"];

export function usePaidPerk(ctx, setPerks) {
  const [busy, setBusy] = useState("");          // id da Melhoria em compra: uma de cada vez
  const [note, setNote] = useState(null);        // { id, text, bad, expired }
  const alive = useRef(true);
  useEffect(() => { alive.current = true; return () => { alive.current = false; }; }, []);

  const buy = async (x) => {
    setBusy(x.id); setNote(null);
    const say = (text, extra = {}) => alive.current && setNote({ id: x.id, text, ...extra });
    try {
      const [{ intent: quote }, wallet] = await Promise.all([api("wallet/intents", { product: x.product }), api("wallet")]);
      if (wallet.snapshot_error === "federation_token_expired") {
        say(errorText(wallet.snapshot_error), { bad: true, expired: true });
        return;
      }
      const balance = wallet.snapshot?.balance;
      const ok = await ctx.confirm({
        title: `Liberar ${x.name}`, confirmLabel: `Pagar ${quote.price} Marizete${quote.price > 1 ? "s" : ""}`,
        body: <p>{x.description} Custa <b>{quote.price} Marizete{quote.price > 1 ? "s" : ""}</b>
          {balance != null && <> (seu saldo: <b>{balance}</b>)</>}, vale para sempre nesta conta e não tem reembolso.</p>,
      });
      if (!ok) return;
      say("Processando a compra…");
      let { intent } = await api(`wallet/intents/${quote.id}`, { key: crypto.randomUUID() });
      for (let i = 0; i < POLLS && alive.current && !FINAL.includes(intent.state); i += 1) {
        await new Promise((done) => setTimeout(done, POLL_MS));
        try { intent = (await api(`wallet/intents/${quote.id}`)).intent; } catch { /* tenta de novo */ }
      }
      const list = await api("perks");
      await ctx.refresh();
      if (alive.current) setPerks(list);
      if (intent.state === "delivered") { ctx.notify(`Melhoria liberada: ${x.name}`); setNote(null); }
      else if (FINAL.includes(intent.state)) say("A compra foi estornada: o Marizete volta para o seu saldo.");
      else say("A entrega está demorando. Não compre de novo: a Melhoria aparece aqui quando chegar.");
    } catch (e) {
      say(e.message, { bad: true, expired: e.code === "federation_token_expired" });
    } finally {
      if (alive.current) setBusy("");
    }
  };
  const renew = (id) => renewAccount("bancada").catch((e) => setNote({ id, text: e.message, bad: true }));
  return { busy, note, buy, renew };
}

export default function PaidPerk({ perk, paid }) {
  const note = paid.note?.id === perk.id ? paid.note : null;
  return (
    <div className="row">
      <button type="button" disabled={!!paid.busy} onClick={() => paid.buy(perk)}>
        <MarizeteIcon size={16} /> Liberar · {perk.marizetes} Marizete{perk.marizetes > 1 ? "s" : ""}
      </button>
      <span className={`small ${note?.bad ? "bad" : "muted"}`} role="status">{note?.text}</span>
      {note?.expired && <button type="button" className="primary" onClick={() => paid.renew(perk.id)}>Renovar conta Marizverso</button>}
    </div>
  );
}
