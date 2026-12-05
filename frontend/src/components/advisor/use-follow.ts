import { useCallback, useEffect, useRef, useState } from "react";

const TOP_GAP_PX = 16;
const HIDDEN_BELOW_PX = 80;

/**
 * Desplazamiento de la conversación: sigue la respuesta sin llevarse la pregunta fuera de la vista,
 * y deja de seguir en cuanto el cliente se mueve por su cuenta.
 */
export function useFollow(changes: unknown[], busy: boolean) {
  const log = useRef<HTMLDivElement>(null);
  const following = useRef(true);
  const live = useRef(false);
  const [below, setBelow] = useState(false);

  const measure = useCallback(() => {
    const element = log.current;
    if (element) setBelow(element.scrollHeight - element.scrollTop - element.clientHeight > HIDDEN_BELOW_PX);
  }, []);

  useEffect(() => {
    if (!busy) return;
    live.current = true;
    following.current = true;
  }, [busy]);

  useEffect(() => {
    const frame = requestAnimationFrame(() => {
      const element = log.current!;
      if (following.current) {
        const bottom = element.scrollHeight - element.clientHeight;
        const question = [...element.querySelectorAll<HTMLElement>("[data-question]")].at(-1);
        // Con el historial se va al final; durante un turno, como mucho hasta dejar la pregunta arriba.
        const top = live.current && question ? Math.min(bottom, question.offsetTop - TOP_GAP_PX) : bottom;
        element.scrollTo({ top, behavior: "smooth" });
      }
      measure();
    });
    return () => cancelAnimationFrame(frame);
  }, [...changes, busy, measure]); // eslint-disable-line react-hooks/exhaustive-deps

  const release = () => {
    following.current = false;
  };

  return {
    below,
    jumpToEnd: () => log.current!.scrollTo({ top: log.current!.scrollHeight, behavior: "smooth" }),
    props: { ref: log, onScroll: measure, onWheel: release, onTouchMove: release, onPointerDown: release },
  };
}
