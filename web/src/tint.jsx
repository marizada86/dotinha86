// Cor do que ajuda e do que atrapalha (PLAN-DOTA86-074, ajuste do playtest): num texto pronto, "+…" fica verde,
// "−…" e "potencial N%" (só aparece abaixo de 100%) ficam vermelhos.
const MARK = /([+−]\d+(?:,\d+)?(?:%| (?:FOR|AGI|INT|UNI)(?![A-Za-z]))?|potencial \d+%)/g;

export function tint(text) {
  if (typeof text !== "string") return text;
  return text.split(MARK).map((part, i) => (i % 2
    ? <span key={i} className={part.startsWith("+") ? "ok" : "bad"}>{part}</span>
    : part));
}
