import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, test } from "node:test";

const script = join(import.meta.dirname, "write-config.ts");
const folders: string[] = [];

after(() => folders.forEach((folder) => rmSync(folder, { recursive: true, force: true })));

function writeConfig({ dotenv, env }: { dotenv?: string; env?: Record<string, string> }) {
  const cwd = mkdtempSync(join(tmpdir(), "write-config-"));
  folders.push(cwd);
  mkdirSync(join(cwd, "public"));
  if (dotenv !== undefined) writeFileSync(join(cwd, ".env"), dotenv);

  const run = spawnSync(process.execPath, [script], {
    cwd,
    // Un API_URL de quien lanza las pruebas (el CI lo define) taparía el .env del caso.
    env: { ...process.env, API_URL: undefined, ...env },
    encoding: "utf8",
  });
  const read = () => JSON.parse(readFileSync(join(cwd, "public/config.json"), "utf8")) as unknown;
  return { ...run, read };
}

test("genera config.json desde .env sin la barra final", () => {
  const run = writeConfig({ dotenv: "API_URL=http://localhost:8000/\n" });
  assert.equal(run.status, 0, run.stderr);
  assert.deepEqual(run.read(), { apiUrl: "http://localhost:8000" });
});

test("la variable del proceso gana a .env", () => {
  const run = writeConfig({ dotenv: "API_URL=http://localhost:8000\n", env: { API_URL: "https://api.example.com" } });
  assert.deepEqual(run.read(), { apiUrl: "https://api.example.com" });
});

for (const [name, dotenv] of [
  ["falta", undefined],
  ["no es una URL", "API_URL=localhost\n"],
  ["no es http", "API_URL=ftp://localhost\n"],
] as const) {
  test(`falla si API_URL ${name}`, () => {
    const run = writeConfig({ dotenv });
    assert.equal(run.status, 1);
    assert.match(run.stderr, /API_URL/);
  });
}
