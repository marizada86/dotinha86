import { useEffect, useRef, useState } from "react";
import { api } from "./api.js";
import { useDismissOutside } from "./ui.jsx";
import { todayCount, todayRows } from "./today.js";
import "./today.css";

/** Coleção, Forja e conjuntos para as linhas que o `me` não traz. Relê quando o `me` muda (depois de cada ação). */
export function useTodayRows(me) {
  const [extra, setExtra] = useState(null);
  useEffect(() => {
    if (!me) return undefined;
    let active = true;
    Promise.all([api("collection"), api("combat/forge"), api("collections")])
      .then(([cards, forge, sets]) => { if (active) setExtra({ cards, forge, sets }); }, () => {});
    return () => { active = false; };
  }, [me]);
  return me ? todayRows(me, extra) : [];
}

export function TodayList({ rows, onPick }) {
  const waiting = todayCount(rows);
  return (
    <>
      {waiting === 0 && <p className="small muted today-empty">Nada esperando por você agora.</p>}
      <ul className="today-list">
        {rows.map((r) => (
          <li key={r.id} className={r.counts ? undefined : "extra"}>
            <span className={r.bad ? "bad" : undefined}>
              {r.text}
              {r.note && <small className={r.note.ok ? "ok" : "bad"}> · {r.note.text}</small>}
            </span>
            <a href={r.href} onClick={onPick}>{r.action}<span className="sr-only">: {r.text}</span></a>
          </li>
        ))}
      </ul>
    </>
  );
}

/** Botão do topo (substitui "Baú grátis"): abre ao passar o mouse; no toque e no teclado, ao acionar. */
export function TodayMenu({ rows, page }) {
  const [open, setOpen] = useState(false);
  const button = useRef(null);
  const box = useRef(null);
  const leave = useRef(null);
  const hovered = useRef(false);
  const count = todayCount(rows);
  useEffect(() => { setOpen(false); }, [page]);
  useEffect(() => () => clearTimeout(leave.current), []);
  useEffect(() => {
    if (!open) return undefined;
    const onKey = (e) => {
      if (e.key !== "Escape") return;
      setOpen(false);
      button.current?.focus();
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open]);
  useDismissOutside(open, () => setOpen(false), box);

  const mouse = (on) => (e) => {
    if (e.pointerType !== "mouse") return;
    clearTimeout(leave.current);
    if (on) { hovered.current = true; setOpen(true); }
    else leave.current = setTimeout(() => setOpen(false), 250);
  };
  // com o painel aberto pelo mouse, o clique não o fecha na cara do jogador
  const click = () => { setOpen((v) => (hovered.current ? true : !v)); hovered.current = false; };

  return (
    <span className="today-menu" ref={box} onPointerEnter={mouse(true)} onPointerLeave={mouse(false)}>
      <button type="button" ref={button} data-guide="topo.hoje" className={`today-toggle ${open ? "on" : ""}`}
        aria-controls="hoje" aria-expanded={open} onClick={click}
        aria-label={count ? `Agora: ${count} ${count === 1 ? "coisa para fazer" : "coisas para fazer"}` : "Agora: nada esperando"}>
        Agora {count > 0 && <b className="today-badge">{count}</b>}
      </button>
      <div id="hoje" className="today-drop" hidden={!open}>
        {open && <TodayList rows={rows} onPick={() => setOpen(false)} />}
      </div>
    </span>
  );
}
