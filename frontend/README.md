# ROMANTEX · Frontend

Next.js con exportación estática. Requiere Node 26 y pnpm.

```bash
cp .env.example .env   # solo la primera vez
pnpm install
pnpm dev               # http://localhost:3000
```

| Comando | Para qué |
|---|---|
| `pnpm build` | Genera el sitio estático en `out/` |
| `pnpm lint` | ESLint |
| `pnpm typecheck` | TypeScript |
| `pnpm test` | Pruebas de la configuración, el catálogo y el chat |
| `pnpm e2e` | Compila y corre los recorridos de Playwright con la API simulada (primera vez: `pnpm exec playwright install chromium`) |

| Variable | Para qué |
|---|---|
| `API_URL` | URL de la API; `dev` y `build` la escriben en `public/config.json` |
| `IMAGES_URL` | Opcional: se antepone a las rutas de imagen relativas (local: `http://localhost:8080`) |

En local, la API y las fotos salen de `../infra/local/dev.sh up`; el sitio debe abrirse en `http://localhost:3000` (CORS). El asesor necesita el agente configurado en la API y gasta saldo de OpenAI. `test-data/` son respuestas capturadas para las pruebas.

`src/styles/design-system/` es copia sin editar de `export/` de la corrida `02-design-system/05-12-2026-16-45-34-fork` del repositorio del informe; para actualizarla, vuelve a copiar los dos `.css`.
