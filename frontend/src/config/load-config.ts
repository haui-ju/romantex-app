import { runtimeConfigSchema, type RuntimeConfig } from "./schema";

export async function loadRuntimeConfig(): Promise<RuntimeConfig> {
  // Sin caché: al levantar AWS de nuevo la URL de la API cambia.
  const response = await fetch("/config.json", { cache: "no-store" });
  if (!response.ok) throw new Error(`config.json respondió ${response.status}`);
  return runtimeConfigSchema.parse(await response.json());
}
