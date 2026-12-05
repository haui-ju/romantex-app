## Context

`src/catalog/source.ts` es el único que conoce el origen de los datos y `src/catalog/schema.ts` ya describe las respuestas. La API local responde con CORS para `http://localhost:3000`; los errores traen `detail` en español. `ConfigProvider` entrega `apiUrl`.

## Goals / Non-Goals

**Goals:** cambiar el origen sin tocar el aspecto de la vista.

**Non-Goals:** caché en disco, paginación, filtros en el servidor.

## Decisions

- **Cliente sin librerías:** `source.ts` pasa a `getProducts(apiUrl, signal)` y `getProduct(apiUrl, sku, signal)` con `fetch` y `AbortSignal.any([signal, AbortSignal.timeout(10000)])`. Un `CatalogError` lleva el estado HTTP y el texto para el cliente: el `detail` de la API si es texto; si no (red, tiempo agotado, forma inválida), uno genérico.
- **TanStack Query:** `staleTime` de 60 s; un reintento automático, ninguno en 404 ni tras agotar el tiempo (el cliente no debe esperar 20 s). Las claves incluyen `apiUrl`.
- **Estados:** `components/catalog-status.tsx` dibuja error y vacío con la marca la carga usa esqueletos (`components/skeleton/`) con las clases de las piezas reales, sin textos ni spinners, por decisión del usuario; la ficha usa el mismo texto y botón dentro del diálogo.
- **Datos que cambian:** la portada guarda `codigo` y `sku` (no el objeto) y la pieza del mosaico su `sku`; si no aparecen en los datos nuevos, usan el de portada.
- **Datos de prueba:** `fixtures/` se mueve a `test-data/` con la lista y un solo detalle; las pruebas inyectan un `fetch` falso. Servirán de base a F5.

## Risks / Trade-offs

- [La forma de la API cambia] → Zod lo detecta y la prueba contra los datos capturados la documenta; no hay generación automática desde el OpenAPI.
- [Actualizar al volver a la pestaña puede cambiar lo que se ve] → es el objetivo; los casos de retirada están cubiertos.
