// Contas da tela da Comunidade (PLAN-DOTA86-068). Sem React: conferidas por `npm run test:community`.
export const percent = (votes, total) => (total > 0 ? Math.round((100 * votes) / total) : 0);

export const votesText = (n) => (n === 1 ? "1 voto" : `${n.toLocaleString("pt-BR")} votos`);

export const pendingText = (n) => (n === 1 ? "Há 1 votação esperando o seu voto" : `Há ${n} votações esperando o seu voto`);

// Sempre no horário de Brasília, como os limites do jogo.
export const when = (iso) => new Date(iso).toLocaleString("pt-BR", {
  timeZone: "America/Sao_Paulo", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit",
}).replace(", ", " às ");

// Fixados do mais antigo ao mais novo (como no Início); o resto continua do mais novo ao mais antigo.
export function splitNotices(history) {
  const pinned = history.filter((n) => n.pinned && !n.ended).reverse();
  return { pinned, others: history.filter((n) => !pinned.includes(n)) };
}
