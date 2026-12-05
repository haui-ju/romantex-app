import { useCallback, useState } from "react";

/** Marca un elemento como visible la primera vez que se acerca a la pantalla. */
export function useReveal() {
  const [revealed, setRevealed] = useState(false);
  const ref = useCallback((element: HTMLElement | null) => {
    if (!element) return;
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (!entry!.isIntersecting) return;
        setRevealed(true);
        observer.disconnect();
      },
      { rootMargin: "60px" },
    );
    observer.observe(element);
    return () => observer.disconnect();
  }, []);
  return { ref, revealed };
}
