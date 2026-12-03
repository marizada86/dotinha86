import { useEffect, useState } from "react";
import { api } from "./api.js";

// Poder do deck selecionado no Modo Carreira, ao lado do item do menu (pedido do dono, 2026-12-02). A escolha fica
// guardada neste navegador; a página avisa o menu quando ela muda.
const KEY = "dota86.pve-deck";
const EVENT = "dota86:deck";

export function savedDeck() {
  try { return localStorage.getItem(KEY) ?? ""; } catch { return ""; }
}

export function saveDeck(id) {
  try { localStorage.setItem(KEY, String(id)); } catch { /* sem armazenamento */ }
  window.dispatchEvent(new Event(EVENT));
}

/** `version` muda quando a conta é relida (deck salvo, fusão, reparo...), para o número acompanhar. */
export function NavDeckPower({ version }) {
  const [info, setInfo] = useState(null);
  useEffect(() => {
    let alive = true;
    const load = async () => {
      try {
        const decks = await api("decks");
        const deck = decks.find((d) => String(d.id) === savedDeck()) ?? decks[0];
        const power = deck ? (await api(`decks/${deck.id}/preview`)).potenciais?.poder_efetivo : null;
        if (alive) setInfo(power == null ? null : { name: deck.name, power: Math.round(power).toLocaleString("pt-BR") });
      } catch { if (alive) setInfo(null); }
    };
    load();
    window.addEventListener(EVENT, load);
    return () => { alive = false; window.removeEventListener(EVENT, load); };
  }, [version]);
  if (!info) return null;
  return (
    <span className="nav-num power" title={`DP (Deck Power): poder do deck ${info.name || "selecionado"}`}>
      <span className="sr-only">: Deck Power </span><small aria-hidden="true">DP</small>{info.power}
    </span>
  );
}
