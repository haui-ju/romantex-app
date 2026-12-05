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
| `pnpm test` | Pruebas de la configuración y del catálogo |

| Variable | Para qué |
|---|---|
| `API_URL` | URL de la API; `dev` y `build` la escriben en `public/config.json` |
| `IMAGES_URL` | Opcional: se antepone a las rutas de imagen relativas (local: `http://localhost:8080`) |

Las fotos en local salen de `../infra/local/dev.sh up`. El catálogo todavía lee `src/catalog/fixtures/`, capturado de la API.

`src/styles/design-system/` es copia sin editar de `export/` de la corrida `02-design-system/05-12-2026-16-45-34-fork` del repositorio del informe; para actualizarla, vuelve a copiar los dos `.css`.
