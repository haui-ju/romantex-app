## Why

El catálogo, la ficha y el asesor solo se comprueban a mano. `solucion.md` pide pruebas del frontend con Playwright y que corran en cada pull request.

## What Changes

- Pruebas de recorrido con Playwright sobre el sitio compilado: catálogo y filtros, ficha, asesor, fallos y celular.
- La API y las imágenes se simulan en el navegador: sin base, sin backend y sin gastar saldo de OpenAI.
- `pnpm e2e` para correrlas en local sin tocar tu `.env`, tu `config.json` ni tu servidor de desarrollo.
- Trabajo nuevo en el flujo de GitHub Actions del frontend.

Fuera de alcance: revisión de accesibilidad con axe, otros navegadores además de Chromium, pruebas contra el backend real y pruebas de carga (infra, I3).

## Capabilities

### New Capabilities
- `pruebas-e2e`: recorridos del cliente comprobados en un navegador con la API simulada.

### Modified Capabilities
- `integracion-continua`: el flujo del frontend ejecuta los recorridos.

## Impact

`frontend/` (dependencia de desarrollo nueva `@playwright/test`, carpeta `e2e/`) y `.github/workflows/frontend.yml`. La primera vez hay que descargar Chromium.
