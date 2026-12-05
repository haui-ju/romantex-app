## Context

El sitio es estático y lee `config.json` al cargar; `test-data/` ya tiene respuestas capturadas de la API. En local suele haber un `pnpm dev` abierto en el 3000, y Next no admite dos en la misma carpeta.

## Goals / Non-Goals

**Goals:** una suite corta que se pueda correr en cualquier momento.

**Non-Goals:** comparar capturas, medir rendimiento, cubrir cada estado de cada componente (para eso están las pruebas de `node --test`).

## Decisions

- **Contra `out/`**, servido por un script mínimo (`e2e/serve.ts`, `node:http`) en el puerto 3100: no choca con tu servidor y prueba lo que se publica.
- **Todo simulado con `page.route`:** `config.json` apunta a `http://api.test`; la API responde desde `test-data/` y las imágenes con un píxel. Así `pnpm build` usa tu configuración normal sin que las pruebas la cambien. Una petición no simulada hace fallar la prueba.
- **Flujo del agente:** un SSE fijo con el formato real, incluido el caso error + contacto.
- **Selectores por rol y nombre accesible**, no por clases.
- **Solo Chromium**, en paralelo; el celular es una prueba con la ventana a 390 px.
- **CI:** trabajo `e2e` en `frontend.yml`: instalar, `pnpm build`, `playwright install --with-deps chromium`, `pnpm e2e`.

## Risks / Trade-offs

- [La API real cambia y la simulación no] → las formas están en Zod y en `test-data/`; la comprobación con el backend real sigue siendo manual.
- [Descargar Chromium alarga el CI] → solo Chromium, en un trabajo aparte.
