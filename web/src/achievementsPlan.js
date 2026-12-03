// Conquistas: onde se faz cada uma, o que vem antes e em que unidade o progresso é contado (PLAN-DOTA86-031 B-003).
// Condição, progresso e título vêm do motor (engine/dota86/achievements.py); aqui fica só a navegação e a ordem da tela.
// `after`: só entra em "Próximas" depois desta. `quick`: um único passo, vai na frente. Secreta não tem entrada.
// tests/test_achievements_web.py confere que toda conquista não secreta do motor está aqui.

export const PLAN = {
  "primeiros-baus": { to: "loja", quick: true },
  "primeiro-deck": { to: "decks", quick: true },
  "deck-completo": { to: "decks", after: "primeiro-deck" },
  "album-25": { to: "loja", percent: true },
  "album-50": { to: "loja", after: "album-25", percent: true },
  "album-100": { to: "loja", after: "album-50", percent: true },
  "primeira-epica": { to: "loja" },
  "primeira-lendaria": { to: "loja", after: "primeira-epica" },
  "todos-os-times": { to: "loja", unit: "times" },
  "time-completo": { to: "colecao?sets" },
  "dinastia": { to: "colecao?sets", after: "time-completo", unit: "times" },
  "campeoes-do-ti": { to: "colecao?sets" },
  "posicao-completa": { to: "colecao?sets" },
  "todas-as-posicoes": { to: "colecao?sets", after: "posicao-completa", unit: "posições" },
  "atributo-completo": { to: "colecao?sets" },
  "todos-os-atributos": { to: "colecao?sets", after: "atributo-completo", unit: "atributos" },
  "loja-completa": { to: "colecao?sets" },
  "arsenal": { to: "colecao?sets", after: "loja-completa", unit: "lojas" },
  "completista": { to: "colecao?sets", unit: "coleções" },
  "olheiro": { to: "pedidos" },
  "primeira-forja": { to: "combate?forja", quick: true },
  "forja-diaria": { to: "combate?forja", after: "primeira-forja", unit: "dias" },
  "primeira-fusao": { to: "combate?fusao", quick: true },
  "alquimia": { to: "combate?fusao", after: "primeira-fusao" },
  "treinador": { to: "combate?treino", level: true },
  "primeira-vitoria": { to: "pve", after: "primeiro-deck", quick: true },
  "pronto-arena": { to: "pve", after: "primeira-vitoria", unit: "passos" },
  "regional": { to: "pve", after: "pronto-arena", unit: "etapas" },
  "profissional": { to: "pve", after: "regional", unit: "etapas" },
  "mundial": { to: "pve", after: "profissional", unit: "etapas" },
  "primeiro-duelo": { to: "pvp", after: "pronto-arena", quick: true },
  "muralha": { to: "pvp", after: "pronto-arena", unit: "vitórias da defesa" },
  "ancestral": { to: "pvp", after: "primeiro-duelo" },
  "imortal": { to: "pvp", after: "ancestral" },
  "fiel": { to: "loja", unit: "dias" },
};

export const GO_LABEL = {
  "loja": "Ir para a Loja",
  "decks": "Ir para Decks",
  "colecao?sets": "Ver Coleções",
  "pedidos": "Pedir personagem",
  "combate?forja": "Ir para a Forja",
  "combate?fusao": "Ir para a Fusão",
  "combate?treino": "Ir para o Treino",
  "pve": "Ir para o Modo Carreira",
  "pvp": "Ir para a Ranked",
};

export const ratio = (a) => (a.progress && a.progress.target > 0 ? Math.min(1, a.progress.value / a.progress.target) : 0);

export const unlockedIds = (items) => new Set(items.filter((a) => a.unlocked_at).map((a) => a.id));

/** O degrau anterior que ainda falta (id), ou null se a conquista já pode ser buscada. */
export function waitingFor(a, done) {
  const prev = PLAN[a.id]?.after;
  return prev && !done.has(prev) ? prev : null;
}

/** "Próximas": uma lista só, sem secreta e sem degrau antes do anterior. Um passo primeiro, depois o maior progresso;
 *  empate fica na ordem do catálogo. */
export function upcoming(items) {
  const done = unlockedIds(items);
  const quick = (a) => (PLAN[a.id]?.quick ? 1 : 0);
  return items.filter((a) => !a.unlocked_at && !a.secret && PLAN[a.id] && !waitingFor(a, done))
    .sort((x, y) => quick(y) - quick(x) || ratio(y) - ratio(x));
}

/** Texto do progresso, com a unidade; null quando não há contagem a mostrar (um passo só). */
export function progressText(a) {
  const p = a.progress;
  if (!p || p.target <= 1) return null;
  const value = Math.floor(p.value);
  const plan = PLAN[a.id] ?? {};
  if (plan.percent) return `${value}% de ${p.target}% das cartas`;
  if (plan.level) return `nível ${value} de ${p.target}`;
  return `${value} de ${p.target}${plan.unit ? ` ${plan.unit}` : ""}`;
}

/** Desbloqueada depois da última visita à tela. */
export const isNew = (a, since) => Boolean(a.unlocked_at) && Date.parse(a.unlocked_at) > since;
