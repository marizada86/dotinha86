// A carta fundida fica com o maior XP das duas e o da outra se perde (services._carry_training). Aqui se decide
// quando avisar (PLAN-DOTA86-066 E6 e F1): só quando há XP a perder, isto é, as DUAS cópias de pro têm XP.
// Confere: npm run test:workshop

/** Os pares em que a fusão joga XP fora. */
export const trainedPairs = (pairs) => pairs.filter(([a, b]) => a.kind === "pro" && Math.min(a.xp ?? 0, b.xp ?? 0) > 0);

/** "fica com 900 XP; perde 150 XP" */
export const xpLine = ([a, b]) => `fica com ${Math.max(a.xp ?? 0, b.xp ?? 0)} XP; perde ${Math.min(a.xp ?? 0, b.xp ?? 0)} XP`;
