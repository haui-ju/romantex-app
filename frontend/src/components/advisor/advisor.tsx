"use client";

import { MessageSquareMore, X } from "lucide-react";
import { useEffect, useRef } from "react";

import type { Assistant } from "@/chat";

import styles from "./advisor.module.css";
import { Composer } from "./composer";
import { Conversation } from "./conversation";
import { Patch } from "./patch";

type Props = {
  assistant: Assistant;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onOpenFabric: (sku: string) => void;
};

export function Advisor({ assistant, open, onOpenChange, onOpenFabric }: Readonly<Props>) {
  const launcher = useRef<HTMLButtonElement>(null);
  const input = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (open) input.current?.focus({ preventScroll: true });
  }, [open]);

  function close() {
    onOpenChange(false);
    launcher.current?.focus({ preventScroll: true });
  }

  return (
    <>
      <button
        ref={launcher}
        type="button"
        className={styles.launcher}
        aria-expanded={open}
        aria-controls="advisor"
        aria-label={open ? "Cerrar el asesor" : "Abrir el asesor"}
        onClick={() => (open ? close() : onOpenChange(true))}
      >
        <Patch className={styles.launcherPatch}>
          <MessageSquareMore size={24} strokeWidth={1.6} />
        </Patch>
        <span className={styles.words}>
          <b>Asesor</b>
          <small>Te ayudo a elegir</small>
        </span>
      </button>
      <aside
        id="advisor"
        className={styles.panel}
        aria-label="Asistente virtual"
        data-open={open}
        inert={!open}
        onKeyDown={(event) => event.key === "Escape" && close()}
      >
        <header>
          <Patch className={styles.headerPatch} />
          <div>
            <strong>Asistente virtual</strong>
            <small>Responde con las telas del catálogo</small>
          </div>
          <button type="button" aria-label="Cerrar" onClick={close}>
            <X size={20} strokeWidth={1.6} />
          </button>
        </header>
        <Conversation assistant={assistant} onOpenFabric={onOpenFabric} />
        <Composer ref={input} assistant={assistant} />
      </aside>
    </>
  );
}
