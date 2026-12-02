import { Glyph } from "./Icons.jsx";
import "./account.css";
import { planOf } from "./account.js";

// Cartão da conta no menu esquerdo (PLAN-DOTA86-022 N3): o nick (abre a troca) e o plano. Assinante vê "DOTA86+ ativo" com a
// validade; faltando 3 dias ou menos, o aviso e "Renovar"; quem não assina vê "Plano gratuito" e o convite. Ouro é o token da
// assinatura (bíblia §2); sem cor de raridade.
const fmt = (d) => d.toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit", year: "numeric" });

export default function AccountCard({ me, onNick }) {
  const plan = planOf(me);
  const name = me.nick || me.username;
  const left = plan.days === 1 ? "falta 1 dia" : `faltam ${plan.days} dias`;
  return (
    <section className={`account-card ${plan.kind}`} aria-label="Sua conta">
      {me.needs_nick
        ? <span className="account-nick muted">Escolha seu nick</span>
        : (
          <button type="button" className="account-nick" data-keeps-panel onClick={onNick} title="Trocar o nick (o nome que os outros jogadores veem)"
            aria-label={`Nick ${name}. Trocar o nick`}>
            <b>{name}</b><span className="small muted">trocar</span>
          </button>
        )}
      {plan.kind === "free" ? (
        <p className="account-plan">
          <span className="account-tag">Plano gratuito</span>
          {plan.expired && <span className="small muted"> · DOTA86+ venceu em {fmt(plan.expired)}</span>}
          <a href="#/marizetes" className="account-link">{plan.expired ? "Renovar o DOTA86+" : "Conhecer o DOTA86+"}</a>
        </p>
      ) : (
        <p className="account-plan" aria-label={plan.forever ? "Assinante DOTA86+" : `Assinante DOTA86+ até ${fmt(plan.until)}, ${left}`}>
          <span className="account-tag"><Glyph id="crown-plus" size={14} /> DOTA86+ ativo</span>
          <span className="small muted">{plan.forever ? "sem data de vencimento" : `até ${fmt(plan.until)} · ${left}`}</span>
          {plan.kind === "expiring" && <a href="#/marizetes" className="account-link warn">Vence em breve · Renovar</a>}
        </p>
      )}
    </section>
  );
}
