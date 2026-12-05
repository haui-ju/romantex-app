import type { UIMessage } from "ai";
import { z } from "zod";

import { apiError } from "./errors.ts";

// Las partes se validan una a una al dibujarlas: una rara no debe tirar toda la conversación.
const historySchema = z.object({
  mensajes: z.array(
    z.object({ id: z.string(), role: z.enum(["user", "assistant"]), parts: z.array(z.looseObject({ type: z.string() })) }),
  ),
});

// Hay una sola conversación hasta que existan usuarios.
export async function getHistory(apiUrl: string, signal?: AbortSignal): Promise<UIMessage[]> {
  const response = await fetch(`${apiUrl}/conversations/1/messages`, { signal });
  if (!response.ok) throw await apiError(response);
  return historySchema.parse(await response.json()).mensajes as UIMessage[];
}
