// Contas da tela da Comunidade (PLAN-DOTA86-068). Sem React: conferidas por `npm run test:community`.
export const percent = (votes, total) => (total > 0 ? Math.round((100 * votes) / total) : 0);

export const votesText = (n) => (n === 1 ? "1 voto" : `${n.toLocaleString("pt-BR")} votos`);

export const pendingText = (n) => (n === 1 ? "Há 1 votação esperando o seu voto" : `Há ${n} votações esperando o seu voto`);

// Sempre no horário de Brasília, como os limites do jogo.
export const when = (iso) => new Date(iso).toLocaleString("pt-BR", {
  timeZone: "America/Sao_Paulo", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit",
}).replace(", ", " às ");

// Mural (PLAN-DOTA86-071)
export const POST_KIND = { tip: "Dica", idea: "Ideia para o jogo" };
export const POST_VIEWS = [["hot", "Em alta"], ["new", "Novos"], ["top", "De sempre"], ["answered", "Respondidas"], ["mine", "Meus posts"]];
export const POST_STATUS = { pending: "Aguardando análise", published: "Publicado", held: "Em revisão", rejected: "Recusado", removed: "Removido" };
export const REPORT_CATEGORIES = [["harassment", "Assédio ou ofensa"], ["spam", "Spam"], ["image", "Imagem imprópria"], ["other", "Outro"]];
export const likesText = (n) => (n === 1 ? "1 curtida" : `${n.toLocaleString("pt-BR")} curtidas`);
export const emptyWallText = (view) => ({
  hot: "Nada em alta nos últimos 30 dias. Veja os mais novos ou publique o seu.",
  answered: "A equipe ainda não respondeu nenhum post.",
  mine: "Você ainda não publicou no Mural.",
}[view] ?? "Ainda não há post no Mural.");
// uma página nova entra no fim, sem repetir o que mudou de posição entre os pedidos
export const appendPosts = (list, page) => [...list, ...page.filter((p) => !list.some((x) => x.id === p.id))];
// imagem do post: cabe no lado maior sem ampliar; cada tentativa reduz a qualidade e depois o tamanho
export function fitSize(width, height, side) {
  const scale = Math.min(1, side / Math.max(width, height));
  return { width: Math.max(1, Math.round(width * scale)), height: Math.max(1, Math.round(height * scale)) };
}
export const shrinkSteps = (side) => [[1, 0.88], [1, 0.75], [0.8, 0.8], [0.64, 0.75], [0.5, 0.7]]
  .map(([scale, quality]) => ({ side: Math.round(side * scale), quality }));
// qual aba abre: #/avisos e ?aba=equipe levam à Equipe
export const communityTab = (hash) => (/^#\/avisos|[?&]aba=equipe/.test(hash) ? "equipe" : "mural");

// Fixados do mais antigo ao mais novo (como no Início); o resto continua do mais novo ao mais antigo.
export function splitNotices(history) {
  const pinned = history.filter((n) => n.pinned && !n.ended).reverse();
  return { pinned, others: history.filter((n) => !pinned.includes(n)) };
}
