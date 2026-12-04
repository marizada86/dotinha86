import { useEffect, useState } from "react";
import { api } from "./api.js";

const PREVIEW_SIZE = 10;

export default function RecentPlayers({ page, navOpen }) {
  const [nicks, setNicks] = useState(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    let active = true;
    api("recent-players").then(({ nicks }) => {
      if (active) {
        setNicks(nicks);
        setError(false);
      }
    }).catch(() => {
      if (active) setError(true);
    });
    return () => { active = false; };
  }, [page, navOpen]);

  const remaining = nicks?.slice(PREVIEW_SIZE) ?? [];
  return (
    <section className="nav-presence" aria-labelledby="recent-players-title">
      <h2 id="recent-players-title">Jogadores nas últimas 24 h{!error && nicks && ` (${nicks.length})`}</h2>
      {error ? <p>Não foi possível carregar a lista.</p> : nicks === null ? <p>Carregando…</p> : nicks.length === 0 ? (
        <p>Nenhum jogador recente.</p>
      ) : (
        <>
          <ul>{nicks.slice(0, PREVIEW_SIZE).map((nick) => <li key={nick}>{nick}</li>)}</ul>
          {remaining.length > 0 && (
            <details>
              <summary>Ver mais ({remaining.length})</summary>
              <ul>{remaining.map((nick) => <li key={nick}>{nick}</li>)}</ul>
            </details>
          )}
        </>
      )}
    </section>
  );
}
