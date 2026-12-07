import { useRef, useState } from "react";

// Toda ação que gasta passa por aqui (Oficina e Elenco): enquanto uma está no ar, o segundo clique é ignorado
// (PLAN-DOTA86-031 X1), com um tempo mínimo entre duas ações mesmo com a API rápida.
const ACTION_GAP_MS = 600;

export default function useRun({ notify, refresh, load, setError }) {
  const busy = useRef(false);
  const [working, setWorking] = useState(false);          // à vista: há um pedido no ar
  const run = async (fn, msg) => {
    if (busy.current) return;
    busy.current = true;
    setWorking(true);
    const gap = new Promise((done) => setTimeout(done, ACTION_GAP_MS));
    setError("");
    try { await fn(); notify(msg); await load(); await refresh(); } catch (e) { setError(e.message); }
    await gap;
    busy.current = false;
    setWorking(false);
  };
  return [run, working];
}
