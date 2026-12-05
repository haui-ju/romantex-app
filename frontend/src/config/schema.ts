import { z } from "zod";

export const runtimeConfigSchema = z.object({
  apiUrl: z.url({ protocol: /^https?$/ }).transform((url) => url.replace(/\/+$/, "")),
});

export type RuntimeConfig = z.infer<typeof runtimeConfigSchema>;
