// "Batalha não vista" (PLAN-DOTA86-062 Lote D): partidas já contadas no servidor cuja janela o jogador não viu até o fim
// (fechou a janela, fechou a aba, perdeu a resposta). Funções sem React. O servidor lista (GET matches/unseen); aqui fica a
// chave de idempotência do POST de partida e o "dispensar" (guardado neste navegador, por conta).
const DISMISS = "dota86.unseen-dismissed";

/** Chave de idempotência de um pedido de partida: repetir o pedido com a mesma chave devolve a mesma partida. */
export function newNonce() {
  const c = globalThis.crypto;
  if (c?.randomUUID) return c.randomUUID();
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 12)}`;
}

/**
 * Guarda a chave de um pedido enquanto ele não tem resposta: se a rede cair (a resposta se perde), o próximo clique repete
 * o pedido com a MESMA chave e o servidor devolve a partida que já gravou, sem cobrar de novo. Qualquer outra resposta
 * (sucesso ou recusa do jogo) encerra o pedido, e o próximo clique é uma partida nova.
 */
export function onceKeeper() {
  let held = null, what = null;
  return {
    /** Chave para o pedido de agora: a mesma de antes se a última tentativa (do MESMO pedido, `sig`) ficou sem resposta. */
    take: (sig = "") => { if (held && what !== sig) held = null; what = sig; return (held ??= newNonce()); },
    /** Chame com o erro do pedido, ou sem argumento se deu certo. */
    settle: (error) => { if (!error || error.status !== 0) held = null; },
  };
}

const store = () => { try { return globalThis.localStorage ?? null; } catch { return null; } };

function readDismissed(player) {
  try {
    const v = JSON.parse(store()?.getItem(DISMISS) ?? "null");
    return v && v.player === String(player) && Array.isArray(v.ids) ? v.ids : [];
  } catch { return []; }
}

export const dismissedIds = (player) => readDismissed(player);

export function dismissMatch(player, id) {
  const ids = [...new Set([...readDismissed(player), id])].slice(-50);
  try { store()?.setItem(DISMISS, JSON.stringify({ player: String(player), ids })); } catch { /* sem armazenamento */ }
}

/** Lista que o aviso mostra: sem as dispensadas, sem a que está travada e sem a que está na janela agora. */
export function visibleUnseen(list, { dismissed = [], lockId = null, watching = () => false } = {}) {
  return (list ?? []).filter((m) => !dismissed.includes(m.id) && m.id !== lockId && !watching(m.id));
}
