import { DefaultChatTransport, type UIMessage, type UIMessageChunk } from "ai";

import { apiError, UNREACHABLE } from "./errors.ts";

const textOf = (message: UIMessage | undefined) =>
  message?.parts.flatMap((part) => (part.type === "text" ? [part.text] : [])).join("") ?? "";

const request: typeof fetch = async (input, init) => {
  const response = await fetch(input, init).catch((error: unknown) => {
    if (init?.signal?.aborted) throw error;
    throw new Error(UNREACHABLE);
  });
  if (!response.ok) throw await apiError(response);
  return response;
};

// El AI SDK deja de leer al recibir `error`, y el backend manda el contacto de WhatsApp después:
// el error se retiene hasta el final del flujo para no perderlo.
function errorLast(): TransformStream<UIMessageChunk, UIMessageChunk> {
  let held: UIMessageChunk | undefined;
  return new TransformStream({
    transform(chunk, controller) {
      if (chunk.type === "error") held = chunk;
      else controller.enqueue(chunk);
    },
    flush(controller) {
      if (held) controller.enqueue(held);
    },
  });
}

export class AssistantTransport extends DefaultChatTransport<UIMessage> {
  constructor(apiUrl: string) {
    super({
      api: `${apiUrl}/chat`,
      fetch: request,
      // El historial ya lo tiene el backend: solo viaja el último mensaje.
      prepareSendMessagesRequest: ({ messages }) => ({ body: { mensaje: textOf(messages.at(-1)) } }),
    });
  }

  protected override processResponseStream(stream: ReadableStream<Uint8Array>): ReadableStream<UIMessageChunk> {
    return super.processResponseStream(stream).pipeThrough(errorLast());
  }
}
