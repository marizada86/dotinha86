// Aviso da renovação semanal de Marizetes (SPEC-DOTA86-018, contrato B-D0 §6 do site). Texto e data ficam aqui,
// sem JSX, para o `npm run test:weekly` conferir sem navegador.
export const WEEKLY_TZ = "America/Sao_Paulo";     // a semana vira quinta 00:00 em Brasília

const parts = new Intl.DateTimeFormat("pt-BR", { timeZone: WEEKLY_TZ, weekday: "short", day: "2-digit", month: "2-digit" });

// "qui, 10/12" a partir de `next_reset_at` (ISO em UTC). Data inválida → "" (o aviso omite a frase).
export function nextResetLabel(iso) {
  const when = new Date(iso);
  if (Number.isNaN(when.getTime())) return "";
  const p = Object.fromEntries(parts.formatToParts(when).map((x) => [x.type, x.value]));
  return `${p.weekday.replace(/\.$/, "")}, ${p.day}/${p.month}`;
}

// { headline, rest } com os textos do contrato do site (B-D0 §6).
export function weeklyMessage(n) {
  const label = nextResetLabel(n.next_reset_at);
  return {
    headline: n.first_time
      ? `Você começa com ${n.balance} Marizetes para testar.`
      : `Seu saldo foi renovado: você tem ${n.balance} Marizetes.`,
    rest: `Enquanto o Marizverso estiver em testes, os saldos voltam para ${n.amount} toda quinta-feira. `
      + `O que você já comprou continua na sua conta.${label ? ` Próxima renovação: ${label}.` : ""}`,
  };
}
