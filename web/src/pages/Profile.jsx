import { useEffect, useState } from "react";
import { api } from "../api.js";
import { FounderSeal } from "../Founder.jsx";
import { TitleTag } from "../Title.jsx";
import { planOf } from "../account.js";
import "../account.css";

// Perfil básico, só o próprio (SPEC-DOTA86-039, B-010b). Abre pelo cartão da conta no menu. Perfil público, vitrine,
// amigos e objetivos ficam para a F6.
const fmt = (d) => d.toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit", year: "numeric" });

function planText(me) {
  const plan = planOf(me);
  if (plan.kind === "free") return plan.expired ? `Gratuito (o Dotinha+ venceu em ${fmt(plan.expired)})` : "Gratuito";
  return plan.forever ? "Dotinha+, sem data de vencimento" : `Dotinha+ até ${fmt(plan.until)}`;
}

export default function Profile({ ctx }) {
  const { me } = ctx;
  const [email, setEmail] = useState(null);
  useEffect(() => { api("profile").then((r) => setEmail(r.email)).catch(() => {}); }, []);
  return (
    <div className="grid profile-page">
      <h1 style={{ margin: 0 }}>Perfil</h1>
      <section className="panel">
        <dl className="profile-list">
          <div><dt>Nick</dt>
            <dd><b>{me.nick || me.username || "sem nick"}</b>
              <button type="button" className="small" data-keeps-panel onClick={ctx.openNick}>Trocar o nick</button></dd></div>
          <div><dt>Título</dt>
            <dd>{me.title ? <TitleTag title={me.title} /> : <span className="muted">sem título</span>}
              <a href="#/conquistas">Escolher nas Conquistas</a></dd></div>
          {me.founder?.is && <div><dt>Selo</dt><dd><FounderSeal founder /></dd></div>}
          <div><dt>Plano</dt>
            <dd><span>{planText(me)}</span><a href="#/marizetes">Ver o Dotinha+</a></dd></div>
          {email && <div><dt>E-mail</dt><dd><span>{email}</span>
            <span className="small muted">só você vê; a troca é na conta Marizverso</span></dd></div>}
        </dl>
      </section>
      <button type="button" className="ghost profile-out" onClick={ctx.logout}>Sair da conta</button>
    </div>
  );
}
