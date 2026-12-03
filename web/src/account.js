// Situação do plano Dotinha+ a partir do `me` (PLAN-DOTA86-022 N3). Pura, sem React: o `test:account` a confere.
export const DAY = 86_400_000;
export const WARN_DAYS = 3;       // aviso de vencimento a partir de 3 dias

/** { kind: "free" | "active" | "expiring", until?, days?, forever?, expired? } */
export function planOf(me, now = new Date()) {
  const until = me.subscriber_until ? new Date(me.subscriber_until) : null;
  const days = until ? Math.ceil((until - now) / DAY) : null;
  if (me.vip) {
    if (!until || until <= now) return { kind: "active", forever: true };                 // concedida sem vencimento (admin)
    return { kind: days <= WARN_DAYS ? "expiring" : "active", until, days, forever: false };
  }
  return { kind: "free", expired: until && until <= now ? until : null };
}
