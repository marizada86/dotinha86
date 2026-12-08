// Sequência de compra e venda do combate novo (SPEC-DOTA86-075-D). Quem diz se uma venda vale é o motor (a prévia traz
// o motivo de cada uma); aqui ficam só as contas da tela. Venda = [item vendido, item que ela ajuda a comprar].

export const sellValue = (item) => Math.floor((item?.cost ?? 0) / 2);

const itemName = (cat, id) => cat.item[id]?.name ?? id;

export const addSale = (slot, sold, target) => [...(slot.sales ?? []), [sold, target]];
export const removeSale = (slot, sold, target) => (slot.sales ?? []).filter(([a, b]) => a !== sold || b !== target);

/** Itens que podem ser vendidos antes do passo `at`: iniciais que estão na mochila e que o passo não consome. */
export function sellable(cat, steps, at, sales = []) {
  const step = steps[at];
  const bag = at > 0 ? steps[at - 1].inventory : [];
  const taken = new Set([...step.expired, ...step.replaces, ...sales.filter(([, target]) => target === step.item).map(([sold]) => sold)]);
  return bag.filter((id) => cat.item[id]?.tier === "initial" && !taken.has(id));
}

/** Tira dos slots as vendas que a prévia recusou. `null` quando não há o que tirar. */
export function pruneSales(slots, sequences) {
  const dropped = [];
  const next = slots.map((slot) => {
    const why = sequences?.[slot.position]?.sales;
    if (!slot.sales?.length || !why || why.length !== slot.sales.length || !why.some(Boolean)) return slot;
    slot.sales.forEach(([sold, target], i) => { if (why[i]) dropped.push({ position: slot.position, sold, target, why: why[i] }); });
    return { ...slot, sales: slot.sales.filter((_, i) => !why[i]) };
  });
  return dropped.length ? { slots: next, dropped } : null;
}

export const droppedText = (cat, dropped) => `Saiu da sequência: ${dropped
  .map((d) => `venda de ${itemName(cat, d.sold)} na Pos ${d.position} (${d.why})`).join("; ")}`;

/** Algum item fica de fora por falta de espaço? */
export const lacksRoom = (sequence) => Boolean(sequence?.steps.some((s) => s.problem === "sem espaço"));
