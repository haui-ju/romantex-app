## Why

`frontend/` solo tiene la configuración de OpenSpec. Antes de construir la vista de catálogo y el chat hace falta el proyecto base: todo el stack instalado, el sistema de diseño aplicado, la configuración de entorno y la verificación automática desde el primer commit.

## What Changes

- Proyecto Next.js con exportación estática (`out/`) y TypeScript estricto.
- Librerías instaladas y listas para los changes siguientes: Tailwind CSS, shadcn/ui, AI SDK v7 (versión fija) con `@ai-sdk/react`, TanStack Query, Streamdown y Zod.
- Tokens y efectos del sistema de diseño (solo modo oscuro, acento `#F59E0B`, Inter).
- `.env` y `.env.example`; de ellos se genera `public/config.json`, que el sitio lee al cargar para saber la URL de la API.
- Una página inicial mínima (marca ROMANTEX) que comprueba el diseño y la carga de la configuración.
- Flujo de GitHub Actions del frontend (lint, tipos, pruebas, `build`, gitleaks) y Dependabot.

Fuera de alcance: la vista de catálogo y el chat (F2 a F4), llamadas a endpoints, Playwright (F5) y el despliegue a S3/CloudFront (infra, I2).

## Capabilities

### New Capabilities
- `sitio-estatico`: el frontend se entrega como sitio estático que no necesita servidor propio.
- `configuracion-ejecucion`: la URL de la API se define en el entorno local y el sitio la lee de `config.json` al cargar.
- `tema-visual`: el sitio usa el sistema de diseño del proyecto, solo en modo oscuro.
- `integracion-continua`: verificación automática y actualización de dependencias del frontend.

### Modified Capabilities

Ninguna.

## Impact

- `frontend/`: proyecto nuevo completo.
- Fuera de `frontend/`, en el mismo repositorio: `.github/workflows/frontend.yml` (nuevo) y una entrada nueva en `.github/dependabot.yml`. No se toca `backend/` ni su flujo.
