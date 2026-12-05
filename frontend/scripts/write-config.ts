import { existsSync, writeFileSync } from "node:fs";

import { runtimeConfigSchema } from "../src/config/schema.ts";

const VARIABLES = { apiUrl: "API_URL", imagesUrl: "IMAGES_URL" } as const;

// loadEnvFile no pisa las variables que ya trae el proceso (por ejemplo las del CI).
if (existsSync(".env")) process.loadEnvFile(".env");

const result = runtimeConfigSchema.safeParse({ apiUrl: process.env.API_URL, imagesUrl: process.env.IMAGES_URL });

if (!result.success) {
  const names = result.error.issues.map((issue) => VARIABLES[issue.path[0] as keyof typeof VARIABLES]);
  console.error(`${names.join(", ")}: falta o no es una URL http(s). Revisa .env (parte de .env.example).`);
  process.exit(1);
}

writeFileSync("public/config.json", `${JSON.stringify(result.data)}\n`);
