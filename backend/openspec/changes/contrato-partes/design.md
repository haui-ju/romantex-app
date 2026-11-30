# Design

## Context

Ver `proposal.md` (Why). La carpeta `backend/` todavía no tiene código: este change crea el primer módulo del backend, el que fija el contrato. El agente (router, Text-to-SQL, búsqueda híbrida) llega después con `api-agente` y el frontend con `chat-streaming`. El protocolo de referencia es el UI Message Stream Protocol del AI SDK v7.

**Formato del protocolo verificado (AI SDK v7, documentación oficial):**
- Cabecera obligatoria para un backend propio: `x-vercel-ai-ui-message-stream: v1`. El stream es SSE.
- `start` lleva `messageId`. Cada llamada al modelo va entre `start-step` y `finish-step`.
- El texto va como `text-start` → `text-delta` (campo `delta`) → `text-end`, con el mismo `id`.
- Las partes de datos usan `type: "data-<nombre>"` con `data`. Si se repite el `id`, la parte se actualiza en lugar de agregarse. Las partes con `transient: true` llegan solo al callback `onData` de `useChat` y **no** aparecen en `message.parts`.
- El stream termina con `finish` y la línea literal `data: [DONE]`. Existe un evento `error` con `errorText`.
- Fuentes: [Stream Protocols v7](https://ai-sdk.dev/v7/docs/ai-sdk-ui/stream-protocol), [Streaming Custom Data](https://ai-sdk.dev/docs/ai-sdk-ui/streaming-data), [docs del paquete ai@7.0.173](https://app.unpkg.com/ai@7.0.173/files/docs/04-ai-sdk-ui/50-stream-protocol.mdx). Al implementar se revisa la versión exacta fijada en `frontend/package.json` y se ajustan los ejemplos si algún campo cambió.

**Diferencias con `solucion.md` §6:**
- El ejemplo de `solucion.md` no incluye `start-step` ni `finish-step`. El contrato los incluye porque la documentación v7 los describe como límites de paso.
- El ejemplo usa claves en inglés (`label`, `buttons`, `name`, `image_url`). El contrato usa claves en español, alineadas con `db.md` y `v_catalogo`.
- `data-status` es transitorio, así que el frontend debe leerlo con `onData`, no desde `message.parts`. Esto se avisa al change `chat-streaming`.

## Goals / Non-Goals

**Goals:**
- Un único lugar con la forma de cada evento y cada parte, del que salen los modelos de Python, los esquemas JSON para el frontend y las pruebas.
- Un codificador SSE que solo pueda emitir eventos válidos.
- Ejemplos de stream reales del proyecto que sirvan de fixture al backend y al frontend.

**Non-Goals:**
- El grafo de LangGraph, las consultas y la redacción de las respuestas (`api-agente`).
- La persistencia real en RDS: aquí solo se define y prueba la conversión stream → partes guardadas → historial, con funciones puras. La escritura en `chat.mensajes` llega con `base-de-datos` y `api-agente`.
- El dibujo de las partes en el frontend.

## Decisions

1. **Modelos Pydantic v2 como fuente única; JSON Schema exportado de ellos.** Cada parte y cada evento es un modelo con validación estricta (`extra="forbid"` en los `data`). Un script exporta `contrato/esquemas/*.schema.json`, que el frontend puede usar para validar en sus pruebas. *Alternativa descartada:* escribir el JSON Schema a mano y generar los modelos, porque Pydantic ya da los validadores que usa el backend en producción y así no hay dos fuentes.

2. **Claves en español dentro de `data`, nombres de tipo como en `solucion.md`.** Los tipos (`data-product_cards`, `data-comparison_table`, `data-actions`, `data-contact`, `data-status`) se conservan porque ya los nombra el informe. Las claves internas (`items`, `etiqueta`, `botones`, `precio_metro`, `imagen_miniatura_url`) siguen a `db.md`. *Alternativa descartada:* claves en inglés como el ejemplo de `solucion.md`, porque obligaría a traducir entre la base y el JSON en cada nodo.

3. **Codificador SSE tipado.** Una clase que recibe modelos de evento, los serializa a `data: <json>\n\n` y lleva el estado (abrió `start`, texto abierto, pasos) para impedir secuencias inválidas: texto sin `text-start`, `finish` dos veces, eventos después de `[DONE]`. *Alternativa descartada:* escribir los `data:` a mano en cada nodo, porque el error de orden aparece recién en el frontend.

4. **Validación de ids en un solo punto.** Una función recibe la parte y el conjunto de ids recuperados; devuelve la parte o `None` y registra los ids desconocidos. `api-agente` la llama antes de emitir. Así la regla se prueba aquí sin el agente.

5. **Conversión stream → partes guardadas como función pura.** Recibe la lista de eventos emitidos y devuelve las `parts` a guardar (une los `text-delta` por `id`, descarta transitorias y control, conserva el orden). La misma función alimenta las pruebas del historial.

6. **Petición: `message` único y campos extra ignorados.** `useChat` con `prepareSendMessagesRequest` envía `{id, message, …}`. El modelo acepta y descarta lo adicional; rechaza `messages` (historial) para que nadie mande el historial completo por error.

7. **CORS por configuración.** Lista de orígenes desde una variable (`CORS_ORIGENES`), sin comodín. En local incluye `http://localhost:3000`.

## Risks / Trade-offs

- [Un cambio menor del protocolo entre versiones del AI SDK] → La versión se fija en `frontend/package.json` y los ejemplos `.sse` se prueban también desde el frontend; si fallan, se actualiza este contrato con un change nuevo.
- [Las claves en español no coinciden con el ejemplo de `solucion.md`] → Se señala al usuario para actualizar ese ejemplo; el contrato manda.
- [Descartar una parte completa por un id inválido oculta tarjetas válidas] → Se prefiere no mostrar nada antes que mostrar un producto inexistente; el texto sigue llegando y el log permite corregir el prompt.
- [`data-status` transitorio no queda en el historial] → Es lo buscado: el avance no es contenido. El frontend lo dibuja con `onData`.

## Migration Plan

No hay versión previa. El módulo se agrega en `backend/` y lo consumen después `api-agente` y el frontend. Volver atrás es borrar el módulo.

## Open Questions

- Versión exacta del AI SDK v7 que fijará el frontend (no cambia el contrato; solo se revisan los ejemplos contra ella).
