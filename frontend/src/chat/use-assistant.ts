import { useChat } from "@ai-sdk/react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useCallback, useEffect, useRef, useState } from "react";

import { useRuntimeConfig } from "@/config/config-provider";

import { statusSchema } from "./contract";
import { errorMessage } from "./errors";
import { getHistory } from "./history";
import { AssistantTransport } from "./transport";

export const MAX_MESSAGE_LENGTH = 1000;

export type Assistant = ReturnType<typeof useAssistant>;

/** La conversación con el agente: historial, envío, avances y errores. */
export function useAssistant() {
  const { apiUrl } = useRuntimeConfig();
  const queryClient = useQueryClient();
  const [transport] = useState(() => new AssistantTransport(apiUrl));
  const [draft, setDraft] = useState("");
  const [progress, setProgress] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const failed = useRef(false);
  const restored = useRef(false);

  const { messages, setMessages, sendMessage, status, error, clearError } = useChat({
    id: "1",
    transport,
    onData: (part) => {
      if (part.type === "data-status") setProgress(statusSchema.safeParse(part.data).data?.etiqueta ?? null);
    },
    onError: () => {
      failed.current = true;
    },
  });

  const historyQuery = {
    queryKey: ["history", apiUrl],
    queryFn: ({ signal }: { signal: AbortSignal }) => getHistory(apiUrl, signal),
    // Después de la primera lectura manda la conversación en pantalla.
    staleTime: Infinity,
    retry: 1,
  };
  const history = useQuery(historyQuery);

  const restore = useCallback(
    (saved: typeof messages) => {
      if (restored.current) return;
      restored.current = true;
      setMessages((current) => [...saved, ...current]);
    },
    [setMessages],
  );

  useEffect(() => {
    if (history.data) restore(history.data);
  }, [history.data, restore]);

  const busy = sending || status === "submitted" || status === "streaming";

  async function deliver(text: string) {
    setSending(true);
    setDraft("");
    setProgress(null);
    clearError();
    failed.current = false;
    // Una pregunta hecha antes de que llegue el historial espera, para quedar debajo de él.
    await queryClient.ensureQueryData(historyQuery).then(restore, () => {});
    await sendMessage({ text });
    // Sin respuesta alguna, el mensaje vuelve al campo para reenviarlo.
    if (failed.current) {
      setMessages((current) => {
        if (current.at(-1)?.role !== "user") return current;
        setDraft(text);
        return current.slice(0, -1);
      });
    }
    setSending(false);
  }

  /** Envía el texto; si el asistente está ocupado, lo deja escrito. */
  function send(text: string) {
    const message = text.trim().slice(0, MAX_MESSAGE_LENGTH);
    if (!message) return;
    if (busy) setDraft(message);
    else void deliver(message);
  }

  return {
    messages,
    draft,
    setDraft,
    send,
    busy,
    progress,
    error: error ? errorMessage(error) : null,
    loadingHistory: history.isPending,
    historyFailed: history.isError,
  };
}
