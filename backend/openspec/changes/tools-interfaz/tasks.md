## 1. Botón con acción del frontend

- [x] 1.1 `api/contract/parts.py`: `ButtonAction` y `Button` con exactamente uno de `prompt`, `url`, `accion`
- [x] 1.2 `behavior/actions.py`: `frontend_action` opcional y exactamente uno entre `prompt` y `frontend_action`
- [x] 1.3 `tools/actions.py`: `ActionButton` con `action` y parámetros tipados; `ChatService` lo mapea a `Button`
- [x] 1.4 `actions.yaml`: `show_detail` y `compare_fabrics`; documentar el modo `frontend_action` en la cabecera

## 2. Variantes por sku

- [x] 2.1 `assistant/products/`: modelos (`ProductCard`, `Comparison`), errores, repositorio por `sku = ANY`, servicio y fábrica
- [x] 2.2 Servicio: orden pedido, sin repetidos, solo a la venta, tabla con filas fijas y nulos como «—»

## 3. Tools de interfaz

- [x] 3.1 `tools/interface/`: `show_product_cards` (1 a 6) y `show_comparison_table` (2 a 4) con artifact y resumen de mostrados y descartados
- [x] 3.2 `search_fabrics` lista las variantes de cada tela; el prompt del SQL pide el `sku`
- [x] 3.3 Registro y grafo: las dos tools para consulta y recomendación solo con el servicio de variantes; fábrica y Studio

## 4. Entrega en el flujo

- [x] 4.1 `ChatService`: leer los artifacts y emitir `data-product_cards` y `data-comparison_table` antes de `data-actions`
- [x] 4.2 Prompts de consulta y recomendación, política v7; `solucion.md` §6 (botón con `accion`, validación contra la base)

## 5. Pruebas y cierre

- [x] 5.1 Pruebas: contrato, acciones, servicio y repositorio de variantes, tools, registro, grafo y flujo SSE
- [x] 5.2 `PATRON.md`, README y prueba de arquitectura; medir `evals/sql-cases.yaml` antes y después
- [ ] 5.3 Suite verde y verificación manual: «muéstrame telas rojas», «compara dos» y «ver detalle»
