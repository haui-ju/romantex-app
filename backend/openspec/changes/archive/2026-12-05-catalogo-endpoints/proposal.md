# Proposal

## Why

La vista de catálogo del frontend (`solucion.md` §6) necesita leer las telas y el detalle de una variante desde la API, para reflejar la base al momento. Hoy la API solo expone el chat y el historial.

## What Changes

- `GET /products`: todas las telas a la venta con sus colores, sin paginación ni filtros.
- `GET /products/{sku}`: tela, variante con créditos de la foto, otros colores y ficha.
- «A la venta» es el mismo criterio de las tarjetas del chat, definido en un solo sitio.

## Capabilities

### New Capabilities
- `catalogo-api`: lectura del catálogo por HTTP para la página web.

### Modified Capabilities

## Impact

Tema nuevo `app/api/products/`, un servicio `imagenes` en `infra/local`, la puerta de `app/assistant/products/` (el criterio de venta), `app/main.py`, pruebas, `PATRON.md`, `README.md` y la fila B29 de `pasos-app.md`. Sin cambios en la base ni en el contrato del chat.
