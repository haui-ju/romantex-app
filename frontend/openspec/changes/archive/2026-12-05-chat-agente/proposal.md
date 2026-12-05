## Why

El asesor todavía muestra una conversación inventada. El agente del backend ya responde en streaming, con tarjetas, tabla, botones y contacto, y guarda el historial: falta que el cliente lo use.

## What Changes

- El panel del asesor envía mensajes a `POST /chat` con `useChat` (solo el último mensaje) y carga el historial de `GET /conversations/1/messages`.
- Respuesta en streaming con Markdown (Streamdown) y los avisos de avance del agente.
- Tarjetas de producto, tabla comparativa, botones (`prompt`, `url`, `accion` `ver_detalle`) y botón de WhatsApp.
- Errores en español, sin perder el botón de WhatsApp que llega cuando el agente falla.
- Las preguntas de la portada y de la ficha se envían de verdad.
- Se retira la conversación de ejemplo.

Fuera de alcance: Playwright (F5), varias conversaciones o usuarios, cambios en el backend.

## Capabilities

### New Capabilities
- `asistente-conversacion`: conversación con el agente, historial, componentes de la respuesta y errores.

### Modified Capabilities
- `asesor-flotante`: las preguntas hechas desde la vista se envían al asistente.

## Impact

Solo `frontend/`. En local hace falta la API con el agente configurado; usar el chat gasta saldo de OpenAI. Sin dependencias nuevas (`ai`, `@ai-sdk/react` y `streamdown` se instalaron en F1).
