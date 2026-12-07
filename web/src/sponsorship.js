// Patrocínio (PLAN-DOTA86-064): formatação dos centésimos de Ponto que o servidor devolve e a regra de exibição.
// O servidor decide tudo; aqui só se mostra. 100 cP = 1 Ponto.

/** Centésimos de Ponto → "0,16", "21,14" ou "5" (sem zeros inúteis). */
export const pts = (cp) => (cp / 100).toLocaleString("pt-BR", { maximumFractionDigits: 2 });

/** Pontos inteiros, para o botão e o saldo. */
export const wholePts = (n) => n.toLocaleString("pt-BR");

/** "às 14h" a partir do instante ISO que o servidor manda. */
export const hourLabel = (iso) => new Date(iso).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });

export const newRequestId = () => crypto.randomUUID?.() ?? `${Date.now()}-${Math.random().toString(36).slice(2, 12)}`;

/** Quanto uma carta rende por dia (cP), com as taxas que vêm em `me.sponsorship.rates`; 0 para herói e item. */
export const cardRate = (rates, kind, rarity) => rates?.[kind]?.[rarity] ?? 0;
