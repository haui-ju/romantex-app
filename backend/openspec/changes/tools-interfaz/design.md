# Design

## Context

Ver `proposal.md`. Las partes ya existen en `api/contract/parts.py`; hoy solo se emite `data-actions` (artifact de `show_actions` leído por `ChatService`). La vista `negocio.v_catalogo` tiene una fila por variante (`sku` único, color, precio, imágenes, atributos). `app` puede leer `negocio`. El SQL prompt prohíbe seleccionar «identificadores internos», por eso el modelo no conoce ids; el `sku` sí es un dato visible.

## Goals / Non-Goals

**Goals**
- Tarjetas y tabla con datos reales, sin que el modelo escriba un precio ni una URL.
- Un botón que ejecute un método del frontend.

**Non-Goals**
- Contacto (B21), historial (B24), recolor de imágenes, paginación.

## Decisions

**1. El modelo pide skus; los datos salen de la base.** Evita que invente precios o imágenes y no obliga a exponer ids internos. Alternativa descartada: pasar ids de `variantes`, porque el SQL no los muestra y el modelo tendría que adivinarlos.

**2. Validar contra la base, no contra lo recuperado en la ejecución.** `solucion.md` pedía «entre los resultados recuperados». Eso exige rastrear los resultados de cada tool (Text-to-SQL devuelve filas arbitrarias) en el estado del grafo. Verificar que el sku exista y esté a la venta da la misma garantía que importa (nada inventado) con una fracción de la complejidad; se anota y se actualiza `solucion.md`.

**3. Caja `assistant/products/`** al nivel de `search`: `models.py` (`ProductCard`, `Comparison`), `errors.py`, `repository.py` (una consulta con `sku = ANY(%s)` sobre la vista), `service.py` y `factory.py` (usa `DATABASE_URL_APP`). Las tools viven en `tools/interface/` y dependen de ella.

**4. Las tools devuelven un artifact** (`content_and_artifact`), igual que `show_actions`: el texto es para el modelo y el artifact (`ProductCards` o `ComparisonTable`, modelos del asistente) lo lee `ChatService`, que lo mapea a las partes del contrato. El asistente no importa de `api/`.

**5. Tabla con filas fijas** definidas en el servicio: Precio por metro, Ancho, Composición, Gramaje, Martindale, Antimanchas, Apta para mascotas, Apta para exterior, Repelente al agua. Los booleanos salen como «Sí»/«No» y los nulos como «—». Un conjunto fijo evita que el modelo elija columnas inexistentes.

**6. Botón con `accion`.** `Button` pasa a exigir exactamente uno de `prompt`, `url` o `accion`; `accion = {nombre, parametros}`. En `actions.yaml` una acción define `prompt` o `frontend_action`; los parámetros declarados se rellenan igual y viajan en `parametros` con su tipo (número como número). Sin `{param}` en `frontend_action`: el nombre es fijo. `label` sigue con placeholders.

**7. Skus al alcance del modelo.** `search_fabrics` consulta las variantes de las telas encontradas (una consulta en `ProductService`) y las lista bajo cada ficha; el SQL prompt pide un `sku` de ejemplo por tela (`GROUP BY tela` y `min(sku)`). Pedir `sku` en cada fila variante se probó primero y bajó el acierto de 22/22 a 18-19/22: una fila por variante agota el `LIMIT` y el modelo ve pocas telas. Con una fila por tela el eval vuelve a 22/22 (3 corridas).

**8. Reparto:** consulta y recomendación reciben las tools de interfaz; los prompts les piden mostrar tarjetas cuando hablan de telas concretas y la tabla cuando comparan. Límite de tarjetas 6, de tabla 4.

## Risks / Trade-offs

- **El modelo no pide tarjetas** → el prompt lo indica; se revisa a mano en Studio. Sin tarjetas la respuesta sigue siendo válida.
- **Un sku válido que no venía de la ejecución** → aceptado (decisión 2): son telas reales.
- **Tabla con telas muy distintas** → filas fijas; los nulos se muestran como «—».
- **Subir el prompt del SQL puede mover el acierto** → se mide antes y después.

## Migration Plan

1. Contrato y diccionario de acciones (botón con `accion`).
2. Caja `products` y tools de interfaz.
3. Grafo, `ChatService` y prompts.
4. Pruebas, documentación y verificación con la base local.

Reversión: quitar las tools del registro; el contrato de botones sigue siendo compatible.
