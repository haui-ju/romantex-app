import { z } from "zod";

const httpUrl = z.url({ protocol: /^https?$/ }).transform((url) => url.replace(/\/+$/, ""));

export const runtimeConfigSchema = z.object({
  apiUrl: httpUrl,
  // Solo hace falta cuando la API entrega rutas relativas (en local); en AWS llegan completas.
  imagesUrl: z.preprocess((value) => value || undefined, httpUrl.optional()),
});

export type RuntimeConfig = z.infer<typeof runtimeConfigSchema>;
