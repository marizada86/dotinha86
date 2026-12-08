// Marcas ao lado dos itens do menu (PLAN-DOTA86-032 B-001, SPEC-DOTA86-026).
import { pts } from "./sponsorship.js";

/** Pontuação da Ranked, em vermelho (pedido do dono). Hoje é a pontuação atual; o MMR novo entra no B-009. */
export function NavRating({ value }) {
  if (value == null) return null;
  return (
    <span className="nav-num mmr" title="Sua pontuação na Ranked">
      <span className="sr-only">: </span><small>MMR</small>{Math.round(value).toLocaleString("pt-BR")}
    </span>
  );
}

/** Ponto na Loja enquanto há baú de graça para abrir (o do dia ou os do pacote inicial). */
export function NavChestDot({ me }) {
  const t = me.today;
  if (!(me.starter?.left > 0 || t.free_chests_claimed < t.free_chests_cap)) return null;
  return (
    <>
      <span className="sr-only">: há baú grátis para abrir</span>
      <span className="nav-dot" title="Há baú grátis para abrir" aria-hidden="true" />
    </>
  );
}

/** Patrocínio (PLAN-DOTA86-064): Pontos por dia ao lado de Elenco; o ponto marca janela pronta para resgatar. */
export function NavSponsorship({ sponsorship }) {
  if (!sponsorship) return null;
  const ready = sponsorship.windows > 0
    ? `${sponsorship.windows === 1 ? "1 janela pronta" : `${sponsorship.windows} janelas prontas`} para resgatar no Elenco ou no Início` : "";
  const title = `Patrocínio: ${pts(sponsorship.daily_cp)} Pontos por dia${ready ? `, ${ready}` : ""}`;
  return (
    <>
      <span className="sr-only">: {title}</span>
      <span className="nav-num sponsor" title={title} aria-hidden="true">+{pts(sponsorship.daily_cp)}<small>/dia</small></span>
      {ready && <span className="nav-dot" title={title} aria-hidden="true" />}
    </>
  );
}

/** Giros disponíveis na Roleta (SPEC-DOTA86-047). */
export function NavWheelSpins({ wheel }) {
  if (!wheel?.spins) return null;
  return (
    <span className="nav-num" title="Giros disponíveis na Roleta">
      <span className="sr-only">: giros disponíveis: </span>{wheel.spins}
    </span>
  );
}

/** Votações abertas em que a conta ainda não votou (PLAN-DOTA86-068). */
export function NavPolls({ community }) {
  if (!community?.pending) return null;
  return (
    <span className="nav-num" title="Votações esperando o seu voto">
      <span className="sr-only">: votações esperando o seu voto: </span>{community.pending}
    </span>
  );
}

/** Posts do Mural esperando a moderação (PLAN-DOTA86-071). */
export function NavQueue({ posts }) {
  if (!posts?.queue) return null;
  return (
    <span className="nav-num" title="Posts esperando análise">
      <span className="sr-only">: posts esperando análise: </span>{posts.queue}
    </span>
  );
}
