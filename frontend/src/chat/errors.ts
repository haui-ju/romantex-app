export const UNREACHABLE = "No pude conectar con el asistente. Inténtalo de nuevo en unos segundos.";
const UNAVAILABLE = "El asistente no está disponible por ahora.";

/** El mensaje en español que la API pone en `detail`, o uno genérico. */
export async function apiError(response: Response): Promise<Error> {
  const body = (await response.json().catch(() => null)) as { detail?: unknown } | null;
  return new Error(typeof body?.detail === "string" ? body.detail : UNAVAILABLE);
}

/** Texto para el cliente. Los TypeError son fallos de red del navegador, en inglés. */
export function errorMessage(error: Error): string {
  return error instanceof TypeError ? UNREACHABLE : error.message;
}
