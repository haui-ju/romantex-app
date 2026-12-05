## Why

El agente solo devuelve texto y botones de mensaje. El contrato ya define `data-product_cards`, `data-comparison_table` y los botones, pero nadie los emite: el frontend (F-) no tiene nada que dibujar. Además, el botón «Ver detalle» de una tarjeta no puede ser un mensaje al chat: necesita que el frontend ejecute un método con parámetros.

## What Changes

- Tools de interfaz `show_product_cards(skus)` y `show_comparison_table(skus)` para consulta y recomendación: el modelo pide **skus**; los datos de cada tarjeta y de la tabla salen de la base (`negocio.v_catalogo`), nunca del modelo.
- Nueva caja `assistant/products/` (modelos, repositorio y servicio) que busca variantes a la venta por sku.
- `ChatService` emite `data-product_cards` y `data-comparison_table` después del texto y antes de los botones.
- **Decisión de contrato:** el botón admite un tercer modo, `accion` (`{"nombre": "ver_detalle", "parametros": {"sku": "…"}}`), además de `prompt` y `url`; exactamente uno de los tres. El frontend ejecuta el método de ese nombre. Se actualiza `solucion.md` §6.
- El diccionario de acciones crece: `ActionDefinition` admite `frontend_action` en lugar de `prompt`; se suman `show_detail` (acción del frontend) y `compare_fabrics` (mensaje que pide comparar).
- Para que el modelo conozca skus: `search_fabrics` lista las variantes de cada tela y el prompt del SQL pide incluir `sku` cuando la fila es una variante.
- Versión del perfil 6 → 7; los prompts de consulta y recomendación enseñan a usar las tools de interfaz.

**Desviación de solucion.md anotada:** el texto dice que la API verifica que los ids existan «entre los resultados recuperados». Aquí se verifica contra la base (el sku existe y está a la venta) y los datos se leen de ahí; no se exige que el modelo lo haya recuperado en esa misma ejecución. Se actualiza `solucion.md` para decirlo.

## Capabilities

### New Capabilities
- `interfaz-productos`: tools de tarjetas y tabla, consulta de variantes por sku y entrega de las partes.

### Modified Capabilities
- `diccionario-acciones`: acciones del frontend y las dos acciones nuevas.
- `contrato-mensaje`: botón con `accion`.

## Impact

- Código: `assistant/products/` (nueva), `assistant/tools/interface/` (nueva), `tools/registry.py`, `agent/factory.py` y `graph.py`, `behavior/actions.py`, `api/contract/parts.py`, `api/chat/service.py`.
- Datos: `behavior-agent/` (actions.yaml, prompts, policy v7), `solucion.md`.
- Sin cambios de base. El historial (guardar partes) es B24.
- Fuera de alcance: `data-contact` (B21), imágenes recoloreadas, paginación de tarjetas.
