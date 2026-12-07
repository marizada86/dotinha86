// Item quebrado (PLAN-DOTA86-063): não se equipa, sai do deck ao quebrar e some 24 h depois se não for consertado.
// O prazo vem do servidor (`broken_until`); aqui só se formata o que falta.
export const isBroken = (card) => card?.kind === "item" && card.durability === 0;

/** Milissegundos até o item sumir, ou null se ele não está quebrado ou o servidor não informou o prazo. */
export function brokenLeftMs(card, now = Date.now()) {
  if (!isBroken(card) || !card.broken_until) return null;
  const until = Date.parse(card.broken_until);
  return Number.isFinite(until) ? Math.max(0, until - now) : null;
}

/** "14 h 22 min", "42 min" ou "menos de 1 min". */
export function formatLeft(ms) {
  if (ms < 60000) return "menos de 1 min";
  const minutes = Math.ceil(ms / 60000);
  const [h, m] = [Math.floor(minutes / 60), minutes % 60];
  return h ? `${h} h${m ? ` ${m} min` : ""}` : `${m} min`;
}

/** "some em 14 h 22 min", ou "conserte na Oficina" sem prazo. */
export function brokenDeadline(card, now = Date.now()) {
  const ms = brokenLeftMs(card, now);
  return ms == null ? "" : `some em ${formatLeft(ms)}`;
}
