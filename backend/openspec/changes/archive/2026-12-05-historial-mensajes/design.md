# Design

## Context

`ChatService` arma las partes al final de `stream_events` (texto en trozos, luego tarjetas, tabla, contacto y botones) y ya tiene los modelos del contrato. `chat.mensajes(conversacion_id, rol, partes jsonb)` existe y `app` puede leer y escribir en `chat`. La conversación 1 la crea el SQL de estructura. El router de conversaciones es un esqueleto.

## Decisions

**1. Un almacén por protocolo.** `ChatService` recibe `history: MessageStore | None` (`save(role, parts)`), definido en `api/chat/service.py`; `ConversationService` lo implementa y `main.py` lo cablea. `chat/` no importa `conversations/` (temas separados de `api/`).

**2. Guardar el mensaje del cliente antes del agente y la respuesta al terminar bien.** Así un fallo del agente deja la pregunta sin respuesta (el cliente la vio) y no deja una respuesta a medias. Las partes de la respuesta son las mismas que se envían, serializadas con `model_dump(mode="json", by_alias=True, exclude_none=True)`; el texto se acumula de los trozos.

**3. Guardar falla abierta.** Un `try/except` registra y sigue; el chat no depende de que el historial funcione. El log no lleva el texto del cliente ni la URL.

**4. Repositorio con psycopg asíncrono**, igual que `products`: una conexión por operación, sin pool nuevo, errores como `HistoryUnavailable` con mensaje fijo. `save` inserta; `latest` lee los últimos 100 con una subconsulta ordenada de forma descendente y vuelve a ordenar ascendente.

**5. Formato de lectura.** `{"mensajes": [{"id": "<id>", "role", "parts"}]}`: `role` y `parts` son los nombres del AI SDK para que el frontend los pase a `useChat` sin traducir; `mensajes` queda como la clave envolvente que ya existía. `parts` se valida contra las partes del contrato sin `data-status`; el rol se traduce de `usuario`/`asistente`.

**6. Sin base, lista vacía.** El servicio es `None` y el router responde `{"mensajes": []}`, como hasta ahora; se avisa en el log al arrancar.

**7. Sin límite configurable ni paginación:** 100 mensajes fijos en el repositorio; se amplía si hace falta.

## Risks / Trade-offs

- **Mensaje del cliente guardado sin respuesta si falla el agente** → es lo que el cliente vio; B25 registrará el error.
- **Historial y checkpointer pueden diverger** (los mensajes olvidados por moderación siguen en el historial de la interfaz) → es intencional: uno es lo que se ve y otro lo que se envía a los modelos.
- **Una conexión por guardado** → dos por intercambio, a un RDS en la misma red; se revisa si la latencia importa.

## Migration Plan

1. Repositorio y servicio con pruebas (integración y unitarias).
2. `ChatService` con el almacén y las partes acumuladas.
3. Router real y cableado en `main.py`.
4. Docs, suite y prueba real: recargar y que vuelva.

Reversión: sin `DATABASE_URL_APP` nada se guarda.
