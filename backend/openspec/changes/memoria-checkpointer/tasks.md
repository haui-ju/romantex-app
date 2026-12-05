## 1. Comportamiento

- [ ] 1.1 `limits.history_messages`, `preferences_prompt` y `preferences-prompt.md` (política v10), con pruebas del lector

## 2. Caja de memoria

- [ ] 2.1 `assistant/memory/`: `Memory` con el saver, el pool y su apertura/cierre, y `build_checkpointer`
- [ ] 2.2 Extractor de preferencias (salida estructurada, `nostream`) y saneado
- [ ] 2.3 Pruebas de la caja; una prueba de integración del saver contra la base de pruebas

## 3. Nodos

- [ ] 3.1 `ModelNode`: recorte a `history_messages` y preferencias como mensaje de datos
- [ ] 3.2 `FixedReplyNode(forget_input)` para `moderated` y `off_topic`
- [ ] 3.3 `agent/nodes/learn.py` y `preferences` en el estado

## 4. Grafo y servidor

- [ ] 4.1 `node_tool_cycle` termina en `learn`; `build_graph` y `build_agent` aceptan el checkpointer y el extractor
- [ ] 4.2 `lifespan` de `main.py`: abrir y cerrar la memoria; si falla, agente sin memoria
- [ ] 4.3 `ChatService` ejecuta con el hilo `1`

## 5. Cierre

- [ ] 5.1 Pruebas del grafo, de la memoria entre dos mensajes y del flujo SSE; arquitectura (`memory` nivel 1)
- [ ] 5.2 `PATRON.md`, README, `solucion.md`, `pasos-app.md` y `temp/b23-*.md`
- [ ] 5.3 Suite, `ruff`, verificación real: «compáralas» y preferencia tras reiniciar el servidor
