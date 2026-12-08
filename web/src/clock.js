// Relógio do jogo (PLAN-DOTA86-065): contas e textos da barra do dia. Os horários vêm em `me.clock`; nada é fixo aqui.
// A hora é sempre a de Brasília e parte do relógio do servidor: aparelho com hora ou fuso errado não desloca a barra.

const ZONE = "America/Sao_Paulo";
const ms = (iso) => Date.parse(iso);
const offsets = new WeakMap();

/** Guarda, na chegada de `me`, quanto o relógio do aparelho difere do servidor. */
export function noteClock(clock, deviceNow = Date.now()) {
  if (clock && !offsets.has(clock)) offsets.set(clock, ms(clock.now) - deviceNow);
}

/** Hora do servidor agora, em milissegundos. */
export function serverNow(clock, deviceNow = Date.now()) {
  noteClock(clock, deviceNow);
  return deviceNow + offsets.get(clock);
}

/** A próxima virada depois do instante em que o servidor montou os dados: passou dela, `me` está velho. */
export function nextBoundary(clock) {
  const generated = ms(clock.now);
  return Math.min(...[...clock.marks, ...clock.later].map((e) => ms(e.at)).filter((at) => at > generated));
}

/** Quanto do dia já passou, de 0 a 1. */
export function dayFraction(clock, now) {
  const start = ms(clock.day_start);
  return Math.min(1, Math.max(0, (now - start) / (ms(clock.day_end) - start)));
}

/** "14h" (com minutos só se houver). */
export function hourText(at) {
  const [h, m] = timeText(at).split(":");
  return m === "00" ? `${h}h` : `${h}h${m}`;
}

/** "13:12". */
export function timeText(at) {
  return new Date(at).toLocaleTimeString("pt-BR", { timeZone: ZONE, hour: "2-digit", minute: "2-digit", hourCycle: "h23" });
}

/** As marcas desenhadas na barra: posição (0 a 1), rótulo e se já passou ou é a próxima. */
export function barMarks(clock, now) {
  const next = clock.marks.map((m) => ms(m.at)).find((at) => at > now);
  return clock.marks.map((m, i) => {
    const at = ms(m.at);
    return { at, pos: dayFraction(clock, at), label: i === clock.marks.length - 1 ? "24h" : hourText(at),
      passed: at <= now, next: at === next };
  });
}

/** O próximo horário de cada ritmo; o que vira junto fica na mesma linha, em ordem de chegada. */
export function upcoming(clock, now) {
  const first = new Map();
  for (const mark of clock.marks) {
    const at = ms(mark.at);
    if (at <= now) continue;
    for (const item of mark.items) if (!first.has(item)) first.set(item, at);
  }
  const rows = new Map();
  for (const [item, at] of first) rows.set(at, [...(rows.get(at) ?? []), item]);
  return [...rows].sort((a, b) => a[0] - b[0]).map(([at, items]) => ({ at, items }));
}

/** "em 48 min", "em 2 h 48 min", "em 10 h". */
export function waitText(at, now) {
  const total = Math.max(1, Math.ceil((at - now) / 60000));
  const h = Math.floor(total / 60), min = total % 60;
  if (!h) return `em ${min} min`;
  return min ? `em ${h} h ${String(min).padStart(2, "0")} min` : `em ${h} h`;
}

/** "segunda, 14/12 · em 7 dias" (dias de calendário em Brasília, a partir do dia dos dados). */
export function laterText(clock, at) {
  const when = new Date(at);
  const weekday = when.toLocaleDateString("pt-BR", { timeZone: ZONE, weekday: "long" }).replace("-feira", "");
  const date = when.toLocaleDateString("pt-BR", { timeZone: ZONE, day: "2-digit", month: "2-digit" });
  const days = Math.round((ms(at) - ms(clock.day_start)) / 86400000);
  return `${weekday}, ${date} · ${days === 1 ? "amanhã" : `em ${days} dias`}`;
}

/** Nome curto (linhas do painel) e o que cada ritmo renova (lista completa). */
export const ITEMS = {
  daily: ["Limites e missões do dia", "Baú grátis, baús comprados, Forja, partidas com recompensa cheia, missões diárias, XP de treino, defesas pagas e repetições contra o mesmo adversário no Competitivo, pedidos e votos de personagem."],
  singles: ["Pacotes avulsos", "O limite de pacotes avulsos da Loja volta a zero."],
  wheel: ["Giros da Roleta", "Entram novos giros grátis, que se acumulam até o limite."],
  sponsorship: ["Patrocínio", "Fica pronta uma janela para resgatar no Início."],
};

export const LATER = {
  wheel_pool: "pool da Roleta",
  mission_week: "semana das missões",
  mission_cycle: "ciclo de recompensas",
  mission_month: "prêmio mensal",
};

export const itemNames = (items) => items.map((id) => ITEMS[id]?.[0] ?? id).join(" · ");

/** "Pool da Roleta e semana das missões". */
export function laterNames(items) {
  const names = items.map((id) => LATER[id] ?? id);
  const text = names.length > 1 ? `${names.slice(0, -1).join(", ")} e ${names.at(-1)}` : names[0] ?? "";
  return text.charAt(0).toUpperCase() + text.slice(1);
}

/** Todos os horários de hoje de um ritmo, para a lista completa: "00h, 08h e 16h". */
export function hoursOf(clock, id) {
  const hours = clock.marks.slice(0, -1).filter((m) => m.items.includes(id)).map((m) => hourText(m.at));
  return hours.length > 1 ? `${hours.slice(0, -1).join(", ")} e ${hours.at(-1)}` : hours[0] ?? "";
}
