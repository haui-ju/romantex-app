import { existsSync, writeFileSync } from "node:fs";

import { runtimeConfigSchema } from "../src/config/schema.ts";

// loadEnvFile no pisa las variables que ya trae el proceso (por ejemplo las del CI).
if (existsSync(".env")) process.loadEnvFile(".env");

const result = runtimeConfigSchema.safeParse({ apiUrl: process.env.API_URL });

if (!result.success) {
  console.error("API_URL falta o no es una URL http(s). Copia .env.example a .env y revisa su valor.");
  process.exit(1);
}

writeFileSync("public/config.json", `${JSON.stringify(result.data)}\n`);
