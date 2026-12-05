## 1. Comportamiento

- [x] 1.1 `limits.history_messages`, `preferences_prompt` y `preferences-prompt.md` (política v10), con pruebas del lector

## 2. Caja de memoria

- [x] 2.1 `assistant/memory/`: `Memory` con el saver, el pool y su apertura/cierre, y `build_checkpointer`
- [x] 2.2 Extractor de preferencias (salida estructurada, `nostream`) y saneado
- [x] 2.3 Pruebas de la caja; una prueba de integración del saver contra la base de pruebas

## 3. Nodos

- [x] 3.1 `ModelNode`: recorte a `history_messages` y preferencias como mensaje de datos
- [x] 3.2 `FixedReplyNode(forget_input)` para `moderated` y `off_topic`
- [x] 3.3 `agent/nodes/learn.py` y `preferences` en el estado

## 4. Grafo y servidor

- [x] 4.1 `node_tool_cycle` termina en `learn`; `build_graph` y `build_agent` aceptan el checkpointer y el extractor
- [x] 4.2 `lifespan` de `main.py`: abrir y cerrar la memoria; si falla, agente sin memoria
- [x] 4.3 `ChatService` ejecuta con el hilo `1`
- [x] 4.4 El clasificador recibe la conversación reciente (`history`) y el prompt lo explica

## 5. Cierre

- [x] 5.1 Pruebas del grafo, de la memoria entre dos mensajes y del flujo SSE; arquitectura (`memory` nivel 1)
- [x] 5.2 `PATRON.md`, README, `solucion.md`, `pasos-app.md` y `temp/b23-*.md`
- [x] 5.3 Suite, `ruff`, verificación real: «compáralas» y preferencia tras reiniciar el servidor
- [x] 5.4 `ChatService` emite lo que arman las tools del camino de recomendación (`TOOL_NODES`) y una prueba lo cubre
