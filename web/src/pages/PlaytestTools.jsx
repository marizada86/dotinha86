import { useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";

// Ferramentas de conta e circuito do playtester. Ajustes de saldo e reset da conta usam eventos Ledger playtest_*.
export default function PlaytestTools({ ctx, active }) {
  const { me, refresh, notify, confirm } = ctx;
  const [circ, setCirc] = useState(null);
  const [stage, setStage] = useState("");
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const operationIds = useRef({});

  const load = () => api("pve/circuits").then((c) => { setCirc(c); setStage(String(c.cleared)); }).catch((e) => setError(e.message));
  useEffect(() => { if (active) load(); }, [active]); // eslint-disable-line react-hooks/exhaustive-deps

  const act = async (body, done) => {
    setError("");
    setBusy(true);
    try { const r = await api("playtest/tools", body); notify(done(r)); await refresh(); await load(); } catch (e) { setError(e.message); } finally { setBusy(false); }
  };
  const newOperationId = () => {
    if (globalThis.crypto?.randomUUID) return globalThis.crypto.randomUUID();
    return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, (c) => {
      const r = Math.random() * 16 | 0;
      return (c === "x" ? r : (r & 3 | 8)).toString(16);
    });
  };
  const accountAction = async (action, fields, message, idempotencyKey = action) => {
    setError("");
    setBusy(true);
    const operationId = operationIds.current[idempotencyKey] ?? (operationIds.current[idempotencyKey] = newOperationId());
    try {
      await api("playtest/tools", { action, ...fields, operation_id: operationId });
      await refresh();
      delete operationIds.current[idempotencyKey];
      notify(message);
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  };
  const reset = async () => {
    if (await confirm({ title: "Começar de novo como conta nova?", confirmLabel: "Reiniciar conta", danger: true,
      body: <div><p>Isso restaura os Pontos, Fragmentos e baús iniciais e apaga sua coleção, decks, partidas, lotes e progresso do jogo. A ação não pode ser desfeita.</p>
        <p>Seu login, nick, permissão Playtester, assinatura e histórico de auditoria serão mantidos. Pedidos comunitários e dados de outros jogadores não serão alterados. O reset fica bloqueado se houver ofertas, trocas, leilões ou compras pendentes.</p></div> })) {
      await accountAction("reset_account", {}, "Conta de teste reiniciada");
    }
  };
  const quickAdjustments = [50, 100, 500, -50, -100, -500];
  const adjustQuickly = (resource, delta) => accountAction(
    "adjust_balance",
    { resource, delta, reason: reason.trim() },
    `${delta > 0 ? "Adicionados" : "Removidos"} ${Math.abs(delta)} ${resource === "points" ? "Pontos" : "Fragmentos"}`,
    `adjust_balance:${resource}:${delta}:${reason.trim()}`,
  );
  const stages = circ ? circ.circuits.flatMap((c) => c.stages.map((s) => ({ ...s, circuit: c.name }))) : [];
  return (
    <div className="grid">
      <section className="panel pt-account" aria-labelledby="pt-tools-t">
        <h2 id="pt-tools-t" style={{ margin: 0 }}>Ferramentas da conta</h2>
        <p className="small muted" style={{ margin: 0 }}>
          Ajuste os saldos da sua conta de teste com valores rápidos. Cada alteração exige um motivo e fica registrada.
        </p>
        <div className="pt-account-reset">
          <div>
            <h3>Começar como conta nova</h3>
            <p className="small muted">Volta ao kit inicial e remove coleção, decks, partidas e progresso. Mantém seu login e o histórico de auditoria. Operações pendentes de mercado precisam ser resolvidas antes.</p>
          </div>
          <button type="button" className="danger" disabled={busy} onClick={reset}>Reiniciar conta de teste</button>
        </div>
        <div className="pt-balance-form">
          <label className="field">
            <span>Motivo do ajuste</span>
            <input maxLength={200} value={reason} onChange={(e) => setReason(e.target.value)} disabled={busy}
              aria-label="Motivo do ajuste de saldo" placeholder="Ex.: testar a loja sem saldo" />
          </label>
          <div className="pt-balance-options">
            {[["points", "Pontos"], ["fragments", "Fragmentos"]].map(([resource, label]) => {
              const balance = Number(me?.[resource] ?? 0);
              return <fieldset className="pt-balance-group" key={resource}>
                <legend>{label} · saldo {balance.toLocaleString("pt-BR")}</legend>
                <div className="pt-balance-actions">
                  {quickAdjustments.map((delta) => {
                    const nextBalance = balance + delta;
                    const valid = Number.isSafeInteger(nextBalance) && nextBalance >= 0 && nextBalance <= 2147483647;
                    const amountLabel = `${delta > 0 ? "+" : ""}${delta}`;
                    return <button key={delta} type="button" disabled={busy || !reason.trim() || !valid}
                      aria-label={`${delta > 0 ? "Adicionar" : "Reduzir"} ${Math.abs(delta)} ${label}`}
                      onClick={() => adjustQuickly(resource, delta)}>{amountLabel}</button>;
                  })}
                </div>
              </fieldset>;
            })}
          </div>
          <p className="small muted" style={{ margin: 0 }}>Informe o motivo; ao clicar em um valor, o saldo muda imediatamente.</p>
        </div>
        <div className="row">
          <button type="button" disabled={busy} onClick={() => act({ action: "reset_day" }, () => "Limites do dia zerados")}>Zerar limites do dia</button>
          <span className="small muted">baús, pacotes avulsos, baú grátis, Forja e recompensa cheia</span>
        </div>
        <div className="row">
          <label className="field">
            <span>Etapas vencidas no circuito</span>
            <select value={stage} onChange={(e) => setStage(e.target.value)} disabled={!circ}>
              <option value="0">Nenhuma (começa na etapa 1)</option>
              {stages.map((s) => <option key={s.stage} value={s.stage}>Até a etapa {s.stage} · {s.circuit} {s.index}/{s.of}</option>)}
            </select>
          </label>
          <button type="button" disabled={busy || !circ || Number(stage) === circ.cleared}
            onClick={() => act({ action: "set_stage", cleared: Number(stage) }, (r) => `Circuito: ${r.to} etapa(s) vencida(s) (antes ${r.from})`)}>
            Definir etapa
          </button>
          {circ && <span className="small muted">agora: {circ.cleared} de {circ.total}</span>}
        </div>
        <p className="small muted" style={{ margin: 0 }}>
          Definir a etapa não paga a 1ª vitória nem os baús das etapas puladas.
        </p>
        {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      </section>
    </div>
  );
}
