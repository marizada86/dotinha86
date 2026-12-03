// "em 5 h 12 min" até os contadores do dia reiniciarem (me.today.resets_at, meia-noite no fuso do jogo)
export function resetText(iso) {
  if (!iso) return "todo dia à meia-noite";
  const min = Math.max(0, Math.round((new Date(iso) - new Date()) / 60000));
  return min >= 60 ? `em ${Math.floor(min / 60)} h ${String(min % 60).padStart(2, "0")} min` : `em ${min} min`;
}
