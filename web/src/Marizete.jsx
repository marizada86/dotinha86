import { useEffect, useState } from "react";
import { api } from "./api.js";

// Símbolo oficial da Marizete (arte do Marizverso; ver public/marizete/MANIFEST.md).
export function MarizeteIcon({ size = 18 }) {
  return (
    <img src="/marizete/marizete-1x.png"
         srcSet="/marizete/marizete-1x.png 1x, /marizete/marizete-2x.png 2x, /marizete/marizete-4x.png 4x"
         width={size} height={size} alt="Marizetes" style={{ verticalAlign: "-3px" }} />
  );
}

// Saldo de Marizetes da conta Marizverso (carteira do central). "—" quando a carteira está desligada.
export function MarizeteBalance({ version }) {
  const [w, setW] = useState(null);
  useEffect(() => { api("wallet").then(setW).catch(() => setW({ enabled: false })); }, [version]);
  const balance = w?.snapshot?.balance;
  const title = !w ? "Carregando…"
    : !w.enabled ? "Saldo da conta Marizverso: a carteira ainda não está ligada neste ambiente"
    : w.snapshot_error === "federation_token_expired" ? "Renove a conta Marizverso para ver o saldo"
    : w.snapshot_error ? "Não foi possível ler o saldo agora" : "Saldo de Marizetes da sua conta Marizverso";
  return (
    <a className="pill" href="#/marizetes" title={title} aria-label={`${title}: ${balance ?? "sem saldo"}. Abrir Dotinha+ e Marizetes`}>
      <MarizeteIcon /> <b>{balance ?? "—"}</b>
    </a>
  );
}
