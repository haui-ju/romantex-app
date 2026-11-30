# Proposal

## Why

El frontend y el backend se construyen en carpetas y changes distintos, pero los une una sola interfaz: la respuesta en streaming de `POST /chat` y el historial de `GET /conversations/1/messages`. Si el formato de los eventos y de las partes propias (tarjetas, tablas, botones, contacto, estado) no queda fijado antes de programar, cada lado lo interpreta a su manera y el chat se rompe en la integración. El backend es el dueño de este contrato y el frontend lo cita.

## What Changes

- Se fija el protocolo de `POST /chat`: SSE con el UI Message Stream Protocol del AI SDK v7 (cabecera `x-vercel-ai-ui-message-stream: v1`), orden de los eventos (`start`, pasos, texto por partes, partes de datos, `finish`, `[DONE]`) y el evento de error.
- Se define el cuerpo de la petición: el frontend envía solo el último mensaje del usuario.
- Se definen las cinco partes propias con su esquema exacto: `data-status` (transitoria, no se guarda), `data-product_cards`, `data-comparison_table`, `data-actions` y `data-contact`.
- Regla de integridad: los ids de tarjetas y tablas deben existir entre los resultados recuperados en esa misma respuesta; si no, la parte no se envía.
- Se define `GET /conversations/1/messages`: el historial en el mismo formato `message.parts`, con el rol traducido (`usuario` → `user`, `asistente` → `assistant`) y sin partes transitorias.
- CORS: solo el origen configurado (el dominio de CloudFront en producción).
- Entregables de implementación: modelos y esquemas JSON de las partes, ejemplos de stream válidos y pruebas que validan eventos y partes. No incluye el agente (router, SQL, búsqueda), que es del change `api-agente`.

## Capabilities

### New Capabilities
- `stream-chat`: protocolo de respuesta de `POST /chat` (eventos SSE, cuerpo de la petición, errores, CORS) y esquema de las partes propias del mensaje.
- `historial-chat`: lectura del historial de la conversación en formato `message.parts` y reglas de qué partes se guardan.

### Modified Capabilities
<!-- Ninguna: es el primer change del backend. -->

## Impact

- **Código nuevo en `backend/`:** módulo del contrato (modelos de partes y eventos, codificador SSE), esquemas JSON exportados, ejemplos de stream y pruebas.
- **Consumidores:** `frontend/` (change `chat-streaming`) lee este contrato; `api-agente` lo usa para emitir las respuestas; `chat.mensajes.partes` (db.md) guarda las partes no transitorias en este formato.
- **Dependencias:** Python 3.12, Pydantic v2, pytest. Sin dependencias de red.
- **Documentación:** `solucion.md` §6 muestra un ejemplo con claves en inglés (`label`, `buttons`, `name`, `image_url`); este contrato usa claves en español y hay que actualizar ese ejemplo (fuera de esta carpeta).
