// Trava depois de iniciar uma partida (pedido do dono, 2026-12-06): a partida já vale no servidor, e fechar a janela da
// batalha não encurta a espera. O jogador fica com a tela travada, com um contador, até acabar o tempo do combate.
// O estado vive no localStorage (sobrevive a recarregar a página) e é de uma conta só. Funções sem React; os eventos
// avisam as outras partes da página e as outras abas.
const KEY = "dota86.battle-lock";
const EVENT = "dota86:battle-lock";
let player = null;
const watching = new Set();

const store = () => { try { return globalThis.localStorage ?? null; } catch { return null; } };
const notify = () => { try { globalThis.window?.dispatchEvent(new Event(EVENT)); } catch { /* sem janela (testes) */ } };

/** Quem está logado: a trava de outra conta não vale para esta. `null` ao sair. */
export function setLockPlayer(id) {
  const next = id == null ? null : String(id);
  if (next !== player) { player = next; notify(); }
}

function read() {
  try {
    const value = JSON.parse(store()?.getItem(KEY) ?? "null");
    return value && typeof value.until === "number" && (typeof value.id === "number" || typeof value.id === "string") ? value : null;
  } catch { return null; }
}

/** Conta logada agora (texto), ou null. */
export const lockPlayer = () => player;

/** A trava da conta atual, ou null. Fica até alguém ver o resultado, mesmo depois de o tempo acabar. */
export function currentLock() {
  const value = read();
  return value && player != null && value.player === player ? value : null;
}

/** Começa a trava de uma partida (`ms` = o tempo do combate em 1×). A mesma partida não reinicia a contagem. */
export function startLock({ id, opponent, ms, now = Date.now() }) {
  if (player == null || !(ms > 0)) return null;
  const old = currentLock();
  if (old && old.id === id) return old;
  const lock = { player, id, opponent: opponent ?? "", started: now, until: now + Math.round(ms) };
  try { store()?.setItem(KEY, JSON.stringify(lock)); } catch { return null; }
  notify();
  return lock;
}

/** Libera a trava (de uma partida, ou qualquer uma sem `id`) da conta atual. */
export function clearLock(id) {
  const value = read();
  if (!value || value.player !== player || (id != null && value.id !== id)) return;
  try { store()?.removeItem(KEY); } catch { /* nada a fazer */ }
  notify();
}

/** De onde vem a partida de uma trava: partida normal ou batalha de um duelo (`duel:<uuid>`). */
export const matchPath = (id) => (typeof id === "string" && id.startsWith("duel:") ? `pvp-diamonds/${id.slice(5)}/battle` : `matches/${id}`);

export const remainingMs = (lock, now = Date.now()) => Math.max(0, lock.until - now);

/** "0:23": segundos que faltam, arredondados para cima. */
export function formatWait(ms) {
  const seconds = Math.ceil(Math.max(0, ms) / 1000);
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
}

/** Janela da batalha aberta para esta partida: a tela travada espera, porque o jogador está assistindo. */
export function setWatching(id, on) {
  if (on) watching.add(id); else watching.delete(id);
  notify();
}
export const isWatching = (id) => watching.has(id);

export function subscribe(listener) {
  const w = globalThis.window;
  if (!w) return () => {};
  w.addEventListener(EVENT, listener);
  w.addEventListener("storage", listener);
  return () => { w.removeEventListener(EVENT, listener); w.removeEventListener("storage", listener); };
}
