## Context

`frontend/` está vacío salvo `openspec/`. El repositorio ya tiene `.gitignore` (ignora `.env`, `node_modules/`, `.next/`, `out/`), `pre-commit` con gitleaks para todo el repo, el flujo `backend.yml` y Dependabot. `solucion.md` fija Next.js con `output: 'export'`, `npm run build`, AI SDK v7, TanStack Query, Streamdown y la URL de la API en `config.json`. CORS del backend ya permite `http://localhost:3000`.

## Goals / Non-Goals

**Goals:** dejar la base de modo que F2 a F4 solo agreguen vistas y datos.

**Non-Goals:** componentes de catálogo o chat, cliente de la API, `/design` (es de F2).

## Decisions

- **Versiones:** Next.js 16, React 19, Tailwind 4, `ai` 7.1.1 y `@ai-sdk/react` 4.0.196 exactas (sin `^`), TanStack Query 5, Streamdown 2, Zod 4. TypeScript 5.9 y ESLint 9, no las mayores más nuevas: `typescript-eslint` no admite TypeScript 7 y se evita depender de plugins sin soporte de ESLint 10.
- **pnpm y Node 26** (decisión del usuario), con `.nvmrc`, `packageManager` en `package.json` y `pnpm-lock.yaml`.
- **Estructura:** `src/app/` (rutas), `src/components/ui/` (shadcn), `src/config/` (esquema, carga y proveedor), `src/query/` (proveedor de TanStack Query), `src/styles/`, `scripts/`.
- **`config.json`:** `scripts/write-config.ts` se ejecuta en `predev` y `prebuild`, lee `.env` con `process.loadEnvFile` (sin `dotenv`) y escribe `public/config.json`. Se usa `API_URL` sin prefijo `NEXT_PUBLIC_` porque no debe quedar incrustada en el código compilado. El esquema Zod es el mismo en el script y en el navegador. `up.sh` sobrescribirá el archivo en S3.
- **Carga de la configuración:** un proveedor en el cliente la pide con TanStack Query (`cache: "no-store"`, sin reintentos infinitos) y entrega `apiUrl` por contexto; así `useChat` y las consultas la reciben igual.
- **Tema:** los dos `.css` exportados se copian sin editar a `src/styles/design-system/`, porque `app/` es otro repositorio y no puede importar desde `INN/`. `globals.css` agrega los alias que shadcn pide y el export no trae (`accent`, `secondary` y sus `foreground`) y las utilidades de efectos y trama. `<html lang="es" class="dark">`. Inter se aloja con `next/font`.
- **Pruebas:** `node --test` sobre el esquema y el script (Node 26 ejecuta TypeScript), sin sumar un framework. Playwright llega en F5.
- **CI:** `frontend.yml` con dos trabajos, `quality` y `secrets` (el de `backend.yml` solo corre con cambios del backend). Misma versión de gitleaks y mismo `checkout`; `pnpm/action-setup` v6.1.1 y `setup-node` v7.2.0 fijados por commit. `API_URL` se define en el flujo.

## Risks / Trade-offs

- [Los tokens copiados se desfasan del sistema de diseño] → el README dice de qué corrida salieron y cómo recopiarlos.
- [`next/font` descarga Inter al compilar] → solo requiere red en el `build`; el sitio publicado no depende de Google.
- [Librerías instaladas que aún no se usan] → pedido explícito de F1; se usan en F3 y F4.
- [`.github/dependabot.yml` es compartido con el backend] → solo se añade una entrada, releyendo el archivo justo antes de editarlo.
