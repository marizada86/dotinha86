// Ordem das fatias e rótulos. As chances vêm do servidor.
const PRIZES = [
  ["fragments_10", "10 frag.", "10 Fragmentos", "frag"],
  ["pack_pros", "Pros", "Pacote de Pro-players", "pack"],
  ["fragments_25", "25 frag.", "25 Fragmentos", "frag"],
  ["chest_1", "1 baú", "1 baú", "chest"],
  ["pack_heroes", "Heróis", "Pacote de Heróis", "pack"],
  ["fragments_50", "50 frag.", "50 Fragmentos", "frag"],
  ["weekly", "Semana", "Carta do pool da semana", "week"],
  ["pack_items", "Itens", "Pacote de Itens", "pack"],
  ["vip", "Dotinha+", "1 mês de Dotinha+", "vip"],
  ["pack_position", "Posição", "Pacote de Posição", "pack"],
  ["chest_2", "2 baús", "2 baús", "chest"],
];
export const PRIZE_NAMES = Object.fromEntries(PRIZES.map(([id, , name]) => [id, name]));

// Com a Roleta pagando Diamantes, a fatia "vip" troca só de rótulo (mesma chance). `diamonds` vem do servidor.
export const prizeName = (id, diamonds) => (id === "vip" && diamonds ? `${diamonds} Diamantes` : PRIZE_NAMES[id] ?? id);

export function wheelSlices(odds, winner, diamonds) {
  return PRIZES.filter(([id]) => odds.has(id) || id === winner)
    .map((slice) => (slice[0] === "vip" && diamonds ? ["vip", `${diamonds} Diam.`, prizeName("vip", diamonds), "vip"] : slice));
}

export function wheelStop(slices, winner, rotation = 0) {
  const index = slices.findIndex(([id]) => id === winner);
  if (index < 0) return null;
  const center = (index + 0.5) * 360 / slices.length;
  return Math.floor(rotation / 360) * 360 + 360 * 5 + (360 - center);
}

// A chave fica na sessão da aba e é gravada antes do POST. A conta usa sua própria chave.
export function readWheelRequest(player, storage) {
  try {
    storage ??= globalThis.sessionStorage;
    const request = JSON.parse(storage.getItem(`dota86:wheel-request:${player}`));
    return ["single", "all"].includes(request?.mode) && typeof request.id === "string"
      && /^[A-Za-z0-9-]{8,60}$/.test(request.id) ? request : null;
  } catch {
    return null;
  }
}

export function saveWheelRequest(player, request, storage) {
  try {
    storage ??= globalThis.sessionStorage;
    const key = `dota86:wheel-request:${player}`;
    if (request) storage.setItem(key, JSON.stringify(request));
    else storage.removeItem(key);
  } catch { /* Sessões sem armazenamento mantêm a chave enquanto a tela estiver montada. */ }
}
