## Why

`GET /conversations/1/messages` devuelve una lista vacía fija y nada de lo que se habla queda guardado: al recargar la página el cliente pierde lo que veía (texto, tarjetas, tabla y botones). `chat.mensajes` ya existe con `partes jsonb` y el contrato de partes (`api/contract/parts.py`) es el mismo formato que se guarda (`solucion.md` §7).

## What Changes

- **Guardar lo hablado:** `POST /chat` guarda el mensaje del cliente al recibirlo y, al terminar bien, la respuesta del asistente con sus partes en el orden en que se muestran (texto, tarjetas, tabla, contacto, botones). Los avisos de avance (`data-status`) no se guardan. Si la respuesta falla, no se guarda ninguna respuesta. Si guardar falla, se registra y el chat sigue.
- **Historial real:** `GET /conversations/1/messages` devuelve los últimos 100 mensajes, del más viejo al más nuevo, como `{"mensajes": [{"id", "role", "parts"}]}` en el formato de `useChat` (`role` `user` o `assistant`, `parts` con las partes del contrato). Otro identificador sigue dando 404. Sin base configurada responde la lista vacía.
- **Estructura:** `api/conversations/` gana `repository.py` (SQL) y `service.py`; `ChatService` recibe un almacén de mensajes opcional por un protocolo, sin importar `conversations`.
- Los mensajes rechazados (moderación o fuera de tema) también se guardan: es lo que el cliente vio.
- Sin cambios de base: usa `chat.mensajes`, conversación 1 y permisos que ya tiene el usuario `app`.

## Capabilities

### New Capabilities
- `historial-mensajes`: guardar el mensaje del cliente y la respuesta con sus partes, y leerlos en el formato de `useChat`.

### Modified Capabilities
- `servidor-api`: el historial deja de ser un esqueleto.

## Impact

- Código: `api/conversations/` (`repository.py`, `service.py`, `router.py`, `schemas.py`), `api/chat/service.py`, `api/chat/router.py`, `main.py`.
- Sin variables nuevas: usa `DATABASE_URL_APP`.
- Fuera de alcance: `chat.ejecuciones` y métricas (B25), borrar historial, varias conversaciones, paginación.
