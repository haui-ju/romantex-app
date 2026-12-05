import { useEffect } from "react";

/** Tiñe la página con el color de la tela elegida. */
export function useAmbient(hex: string): void {
  useEffect(() => {
    document.documentElement.style.setProperty("--ambient", hex);
  }, [hex]);
}
