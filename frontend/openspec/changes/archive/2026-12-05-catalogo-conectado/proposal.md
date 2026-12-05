## Why

La vista funciona con respuestas capturadas: un precio, un stock o una tela nueva en la base no se ven en la web. Los endpoints de productos ya existen y permiten mostrar el catálogo al momento.

## What Changes

- El catálogo y la ficha se piden a `GET /products` y `GET /products/{sku}` en la URL de `config.json`.
- Esqueletos de carga, estado de error con «Reintentar» y catálogo vacío; la ficha muestra el mensaje de la API en 404 y 503.
- La vista tolera que los datos cambien mientras está abierta (una tela o un color que deja de venderse).
- Los datos capturados salen del sitio y quedan solo como datos de prueba, reducidos.

Fuera de alcance: chat, historial y `useChat` (F4); Playwright (F5); cambios en el backend.

## Capabilities

### New Capabilities
- `datos-catalogo`: de dónde salen los datos del catálogo y qué ve el cliente mientras llegan o si fallan.

### Modified Capabilities
- `catalogo-visual`: opción «Todos», botón «Borrar filtros» y nueva marca del color elegido (pedido durante el apply).

## Impact

Solo `frontend/`. En local hace falta la API levantada (`infra/local/dev.sh up`); su CORS ya admite `http://localhost:3000`. Sin dependencias nuevas.
