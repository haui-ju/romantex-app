## 1. Cliente de la API

- [x] 1.1 Reescribir `source.ts` con `fetch`, tiempo límite y `CatalogError`, y mover los datos capturados a `test-data/`; verificar con pruebas de lista, detalle, 404, 503, red caída y forma inválida
- [x] 1.2 Adaptar `queries.ts` (URL de la configuración, `staleTime`, reintentos); verificar con `pnpm typecheck` y que no quedan importaciones de datos capturados fuera de las pruebas

## 2. Estados en la vista

- [x] 2.1 Esqueletos de carga, error con «Reintentar» y vacío; verificar en el navegador con respuestas simuladas caída, lenta y vacía
- [x] 2.2 Errores de la ficha (404 sin reintento, 503 con «Reintentar»); verificar en el navegador con respuestas simuladas
- [x] 2.3 Tolerar telas y colores retirados en portada y mosaico; verificar en el navegador cambiando la respuesta simulada y provocando la actualización

- [x] 2.4 Opción «Todos», «Borrar filtros» y color elegido con visto; verificar con prueba y `pnpm build`

## 3. Cierre

- [x] 3.1 Actualizar el README; verificar contra la API real catálogo, ficha de un color distinto, filtros y fotos, cambiando un precio en la base y recargando, sin errores de consola
- [x] 3.2 Pasar instalación limpia, `pnpm lint`, `pnpm typecheck`, `pnpm test` y `pnpm build`

## Workflow follow-up

- El usuario hace el commit; archivar el change.
