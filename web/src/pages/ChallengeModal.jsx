import { useLayoutEffect, useRef } from "react";
import { createPortal } from "react-dom";
import "../challenge.css";

// Assim como a janela da batalha, fica abaixo do holofote e dos diálogos nativos do jogo.
export default function ChallengeModal({ children, titleId, onClose }) {
  const modal = useRef(null);
  useLayoutEffect(() => {
    const previousFocus = document.activeElement;
    const shell = document.querySelector(".shell");
    const alreadyInert = shell?.inert;
    if (shell) shell.inert = true;
    modal.current?.focus({ preventScroll: true });
    return () => {
      if (shell) shell.inert = alreadyInert;
      if (previousFocus?.isConnected) previousFocus.focus({ preventScroll: true });
    };
  }, []);

  const onKeyDown = (event) => {
    if (event.target.closest("dialog[open]") || document.querySelector(".guide-layer")) return;
    if (event.key === "Escape") {
      event.preventDefault();
      event.stopPropagation();
      if (!event.repeat) onClose();
      return;
    }
    if (event.key !== "Tab") return;
    const buttons = [...modal.current.querySelectorAll("button, select, input, a[href], summary, textarea, [tabindex]")]
      .filter((control) => !control.matches(":disabled") && control.tabIndex >= 0 && control.getClientRects().length > 0);
    const index = buttons.indexOf(document.activeElement);
    if (event.shiftKey ? index <= 0 : index < 0 || index === buttons.length - 1) {
      event.preventDefault();
      buttons.at(event.shiftKey ? -1 : 0)?.focus();
    }
  };

  return createPortal(
    <div className="challenge-modal">
      <section ref={modal} className="challenge-dialog" role="dialog" aria-modal="true" aria-labelledby={titleId}
        tabIndex={-1} onKeyDown={onKeyDown}>
        {children}
      </section>
    </div>,
    document.body,
  );
}
