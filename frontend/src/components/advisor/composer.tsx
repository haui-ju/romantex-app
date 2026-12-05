import { ArrowUp } from "lucide-react";
import { useEffect, type Ref, useImperativeHandle, useRef } from "react";

import { MAX_MESSAGE_LENGTH, type Assistant } from "@/chat";

import styles from "./composer.module.css";

export function Composer({ assistant, ref }: Readonly<{ assistant: Assistant; ref: Ref<HTMLTextAreaElement | null> }>) {
  const { draft, setDraft, send, busy } = assistant;
  const field = useRef<HTMLTextAreaElement>(null);
  useImperativeHandle(ref, () => field.current!, []);

  // El campo crece con el texto hasta el máximo que fija el CSS.
  useEffect(() => {
    const element = field.current!;
    element.style.height = "auto";
    element.style.height = `${element.scrollHeight}px`;
  }, [draft]);

  function submit(event?: React.FormEvent) {
    event?.preventDefault();
    if (!busy) send(draft);
  }

  function keyDown(event: React.KeyboardEvent) {
    // Enter envía y Mayús + Enter salta de línea; componiendo un carácter (teclados asiáticos) no se toca.
    if (event.key !== "Enter" || event.shiftKey || event.nativeEvent.isComposing) return;
    event.preventDefault();
    submit();
  }

  return (
    <form className={styles.composer} onSubmit={submit}>
      <textarea
        ref={field}
        rows={2}
        aria-label="Tu mensaje"
        placeholder="Describe lo que buscas: uso, color, quién vive en casa…"
        maxLength={MAX_MESSAGE_LENGTH}
        value={draft}
        onChange={(event) => setDraft(event.target.value)}
        onKeyDown={keyDown}
      />
      <button type="submit" aria-label="Enviar" disabled={busy || !draft.trim()}>
        <ArrowUp size={22} strokeWidth={1.8} />
      </button>
    </form>
  );
}
