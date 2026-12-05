import { defineConfig, devices } from "@playwright/test";

// Puerto propio: no choca con un `pnpm dev` abierto.
const URL = "http://localhost:3100";

export default defineConfig({
  testDir: "e2e",
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 1 : 0,
  reporter: "dot",
  use: { baseURL: URL, trace: "retain-on-failure" },
  projects: [{ name: "chromium", use: devices["Desktop Chrome"] }],
  webServer: { command: "node e2e/serve.ts", url: URL },
});
