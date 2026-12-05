"use client";

import { ArrowUp, MessageSquareMore, X } from "lucide-react";
import { useEffect, useRef } from "react";

import type { Fabric } from "@/catalog";

import styles from "./advisor.module.css";
import { SampleConversation } from "./sample-conversation";

type Props = {
  fabrics: Fabric[];
  open: boolean;
  question: string | null;
  onOpenChange: (open: boolean) => void;
  onAsk: (question: string) => void;
  onOpenFabric: (sku: string) => void;
};

export function Advisor({ fabrics, open, question, onOpenChange, onAsk, onOpenFabric }: Readonly<Props>) {
  const launcher = useRef<HTMLButtonElement>(null);
  const input = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (open) input.current?.focus({ preventScroll: true });
  }, [open, question]);

  function close() {
    onOpenChange(false);
    launcher.current?.focus({ preventScroll: true });
  }

  function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const message = String(new FormData(event.currentTarget).get("message")).trim();
    if (!message) return;
    event.currentTarget.reset();
    onAsk(message);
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
        <span className={styles.patch}>
          <MessageSquareMore size={24} strokeWidth={1.6} />
        </span>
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
          <div>
            <strong>Asistente virtual</strong>
            <small>Responde con las telas del catálogo</small>
          </div>
          <button type="button" aria-label="Cerrar" onClick={close}>
            <X size={20} strokeWidth={1.6} />
          </button>
        </header>
        <SampleConversation fabrics={fabrics} question={question} onOpenFabric={onOpenFabric} />
        <form onSubmit={submit}>
          <input ref={input} name="message" aria-label="Tu mensaje" placeholder="Describe lo que buscas" autoComplete="off" />
          <button type="submit" aria-label="Enviar">
            <ArrowUp size={20} strokeWidth={1.6} />
          </button>
        </form>
      </aside>
    </>
  );
}
