// "Sim, tenho certeza" (SPEC-DOTA86-028): grupos de confirmação que o jogador pode desligar. Começam todos ligados
// (pedindo confirmação) e a escolha fica no aparelho. Fora destes grupos, a janela sempre aparece.
export const SURE_GROUPS = [
  ["compras", "Compras com Pontos (baús, temático, pacote avulso)"],
  ["reparos", "Reparos em lote e do deck"],
  ["fusoes", "Fusão em lote"],
  ["queimas", "Queimar cópias sugeridas"],
  ["desmontar", "Desmontar só Comuns repetidas"],
];

const key = (player) => `dota86.sure.${player}`;

export function sureOff(player) {
  try { return new Set(JSON.parse(localStorage.getItem(key(player)) ?? "[]")); } catch { return new Set(); }
}

export function setSureOff(player, set) {
  try { localStorage.setItem(key(player), JSON.stringify([...set])); } catch { /* sem armazenamento: segue confirmando */ }
}

/** true quando a janela deste grupo não precisa aparecer. */
export const skips = (me, group) => !!group && !!me?.perks?.includes("sure") && sureOff(me.player).has(group);
