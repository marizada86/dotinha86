import { Glyph } from "./Icons.jsx";
import "./account.css";
import { FounderSeal } from "./Founder.jsx";
import { planOf } from "./account.js";

// Cartão da conta no menu esquerdo (PLAN-DOTA86-022 N3, compacto desde o PLAN-DOTA86-032): nick (abre a troca) e plano na
// mesma linha. Assinante vê a validade; faltando 3 dias ou menos, o aviso e "Renovar". O convite para quem não assina é o
// item DOTA86+ do menu. Ouro é o token da assinatura (bíblia §2); sem cor de raridade.
const fmt = (d) => d.toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit", year: "numeric" });

export default function AccountCard({ me, onNick }) {
  const plan = planOf(me);
  const name = me.nick || me.username;
  const left = plan.days === 1 ? "falta 1 dia" : `faltam ${plan.days} dias`;
  return (
    <section className={`account-card ${plan.kind}`} aria-label="Sua conta">
      <div className="account-line">
        {me.needs_nick
          ? <span className="account-nick muted">Escolha seu nick</span>
          : (
            <button type="button" className="account-nick" data-keeps-panel onClick={onNick} title="Trocar o nick (o nome que os outros jogadores veem)"
              aria-label={`Nick ${name}. Trocar o nick`}>
              <b>{name}</b>
            </button>
          )}
        {plan.kind === "free"
          ? <span className="account-tag">Gratuito</span>
          : <span className="account-tag"><Glyph id="crown-plus" size={14} /> DOTA86+</span>}
      </div>
      {me.founder?.is && <p className="account-plan"><FounderSeal founder /></p>}
      {plan.kind === "free" ? plan.expired && (
        <p className="account-plan">
          <span className="small muted">DOTA86+ venceu em {fmt(plan.expired)}</span>
          <a href="#/marizetes" className="account-link">Renovar o DOTA86+</a>
        </p>
      ) : (
        <p className="account-plan" aria-label={plan.forever ? "Assinante DOTA86+" : `Assinante DOTA86+ até ${fmt(plan.until)}, ${left}`}>
          <span className="small muted">{plan.forever ? "sem data de vencimento" : `até ${fmt(plan.until)} · ${left}`}</span>
          {plan.kind === "expiring" && <a href="#/marizetes" className="account-link warn">Vence em breve · Renovar</a>}
        </p>
      )}
    </section>
  );
}
