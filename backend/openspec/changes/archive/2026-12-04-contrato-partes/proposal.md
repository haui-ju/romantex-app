# Proposal

## Why

`POST /chat` emite hoy un SSE provisional (`{"texto": …}`, `{"error": …}`) que el frontend no puede leer con `useChat`. El backend es el **dueño del contrato** de la respuesta (`solucion.md` §6, `openspec/config.yaml`): el frontend y el historial (`chat.mensajes.partes`) lo citan. Conviene fijarlo ahora, antes de que los nodos de B11 en adelante empiecen a producir tarjetas, tablas y botones, para que cada uno nazca contra un formato ya probado.

## What Changes

- **El flujo de `POST /chat` pasa al UI Message Stream Protocol del AI SDK**: cabecera `x-vercel-ai-ui-message-stream: v1` y eventos `start` → `start-step` → `text-start` / `text-delta` / `text-end` → `finish-step` → `finish` → `[DONE]`. Un fallo del modelo emite un evento `error` y cierra con `finish` y `[DONE]`. **BREAKING** respecto al formato provisional de B8 (aún no hay frontend que lo use).
- **Nueva carpeta `app/api/contract/`** (compartida por `chat` y, en B24, `conversations`) con modelos Pydantic v2:
  - `parts.py`: las partes del mensaje, `text` y las cinco `data-*` (`data-product_cards`, `data-comparison_table`, `data-actions`, `data-contact`, `data-status`), con las claves de `solucion.md` (`items`, `botones`, `etiqueta`, `precio_metro`…).
  - `events.py`: los eventos del flujo y su serialización a una línea SSE.
- `api/chat/sse.py` se reemplaza por ese módulo; `ChatService` emite los eventos nuevos y `ChatRequest` mantiene `{"mensaje": …}` (el frontend envía solo el último mensaje con `prepareSendMessagesRequest`).
- **Ningún nodo genera aún las partes `data-*`**: solo existen como modelos probados y el servicio las sabe emitir. El texto sigue saliendo como `text-delta`.
- **Fuera de alcance:** generar tarjetas, tablas o botones (B14 en adelante); `data-status` real desde nodos; `GET /conversations/…` (B24); guardar partes en la base; cambiar `{"mensaje"}`; el frontend.

## Capabilities

### New Capabilities
- `contrato-mensaje`: el formato del mensaje del asistente (lista de partes y sus datos) y de los eventos del flujo que lo entrega.

### Modified Capabilities
- `servidor-api`: el requisito «Endpoint de chat con streaming» deja de ser provisional y pasa a usar el UI Message Stream Protocol con su cabecera.

## Impact

- **Código:** nuevo `backend/app/api/contract/`; cambian `api/chat/service.py` y `router.py`; se elimina `api/chat/sse.py`; `PATRON.md`.
- **Pruebas:** `tests/api/chat/test_sse.py`, `test_service.py` y `tests/api/test_endpoints.py` se reescriben al formato nuevo (cambia el comportamiento, no solo rutas); pruebas nuevas en `tests/api/contract/`.
- **Dependencias:** ninguna nueva (Pydantic ya está).
- **API:** cambia la forma de los eventos y se agrega una cabecera; la ruta, el cuerpo de entrada y los códigos HTTP (200, 422, 503) no cambian.
