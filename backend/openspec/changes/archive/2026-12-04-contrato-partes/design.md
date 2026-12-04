## Context

B8 dejó `api/chat/sse.py` con tres funciones (`text_event`, `error_event`, `DONE`) y un formato provisional. `solucion.md` §6 define el destino: UI Message Stream Protocol del AI SDK, con partes `data-*` propias. El mismo formato de partes se guardará en `chat.mensajes.partes` (B24) y lo devolverá `GET /conversations/1/messages`, así que el contrato no pertenece a `chat/` sino a una carpeta compartida de `api/`. Todavía ningún nodo produce tarjetas, tablas o botones.

## Goals / Non-Goals

**Goals**
- Un solo lugar (`api/contract/`) que define las partes y los eventos, con modelos Pydantic probados.
- `POST /chat` ya habla el protocolo: `useChat` podrá leerlo sin código propio.
- Que los changes siguientes solo construyan una parte y la emitan, sin decidir formatos.

**Non-Goals**
- Generar partes desde nodos, `data-status` real, historial, guardado en la base, el frontend.

## Decisions

**1. Carpeta `api/contract/` y no dentro de `chat/`.** Las partes las usan `chat` (flujo) y `conversations` (historial, B24). Archivos: `parts.py` (modelos de las partes y sus datos) y `events.py` (eventos del flujo y serialización). Alternativa descartada: `app/contract/` fuera de `api/`; el contrato es de la capa HTTP y `PATRON.md` separa lo expuesto (`api/`) de lo transversal (`common/`).

**2. Modelos Pydantic con unión discriminada por `type`.** Cada parte es una clase con `type: Literal["data-…"]`, `data` tipado y `model_config = ConfigDict(extra="forbid")`. `Part` es la unión discriminada; sirve para validar tanto lo que se emite como (en B24) lo que se lee de `chat.mensajes.partes`. Alternativa descartada: dicts a mano (la regla del proyecto es Pydantic).

**3. Claves en español, `type` en el formato del AI SDK.** Los campos de `data` siguen `solucion.md` y `db.md` (`items`, `botones`, `etiqueta`, `precio_metro`…); los `type` (`data-product_cards`, `text-delta`…) no se traducen porque el SDK los define.

**4. Formas de las partes** (las dos primeras se toman de `solucion.md`; las otras se fijan aquí y el frontend las cita):

| Parte | `data` |
|---|---|
| `data-product_cards` | `{items: [{id, sku, nombre, color, precio_metro, moneda, imagen_miniatura_url, imagen_url}]}` |
| `data-actions` | `{botones: [{etiqueta, prompt` **o** `url}]}` (exactamente uno de los dos) |
| `data-status` | `{etiqueta}` y siempre `transient: true` |
| `data-comparison_table` | `{columnas: [str], filas: [{atributo, valores: [str]}]}` (una columna por tela; `valores` tiene un elemento por columna) |
| `data-contact` | `{etiqueta, url, motivo}` (`url` es el enlace de WhatsApp ya armado con el mensaje escrito) |

**5. Eventos como modelos, serialización en un solo punto.** `events.py` define un modelo por tipo de evento y una función `to_sse(evento)` que hace `model_dump_json(by_alias=True, exclude_none=True)` y arma `data: <json>\n\n`; los acentos no se escapan (`ensure_ascii` no aplica a `model_dump_json`, que ya emite UTF-8). `DONE` queda como constante. Así el servicio no arma JSON a mano.

**6. Secuencia del flujo.** `ChatService` emite: `start` (con `messageId` = `msg_` + uuid), `start-step`, `text-start` (id `txt_1`) al primer trozo, un `text-delta` por trozo, `text-end`, `finish-step`, `finish`, `[DONE]`. Si el modelo falla: se cierra el texto abierto (si lo hay), `error` con `errorText` = `messages.model_error`, `finish` y `[DONE]`. Si falla antes de cualquier trozo no se abre `text-start`.

**7. Cabecera en el router.** `x-vercel-ai-ui-message-stream: v1` se agrega a los `headers` de `StreamingResponse` junto a `Cache-Control` y `X-Accel-Buffering`; el nombre queda en una constante de `contract/events.py`.

**8. Entrada sin cambios.** `ChatRequest` sigue siendo `{"mensaje": …}` en `chat/schemas.py`. El frontend envía solo el último mensaje con `prepareSendMessagesRequest` y su texto como `mensaje`, así no hay que decodificar el cuerpo nativo del SDK (`messages`, `trigger`…) ni aparece un segundo formato de entrada. La nota anterior de `pasos-app.md` mencionaba un `request.py`; no hace falta.

**9. Versión del protocolo.** `solucion.md` fija el AI SDK en v7 y avisa que el formato cambia entre versiones mayores. Los nombres de evento de este change (`start`, `start-step`, `text-start/delta/end`, `data-*`, `error`+`errorText`, `finish-step`, `finish`) son los del UI Message Stream v1; **se confirman contra la documentación de la versión fijada antes de dar por bueno el apply** (tarea 4.2), y si algo difiere se corrige solo `events.py`. **Confirmado en el apply** contra https://ai-sdk.dev/docs/ai-sdk-ui/stream-protocol: nombres de evento, `errorText`, `[DONE]` y la cabecera coinciden; `finish` admite además `finishReason` (se usa `stop` o `error`). Los campos `id` y `transient` de las partes `data-*` no salen en esa página (sí en «Streaming Custom Data») y están cubiertos por las pruebas, no por un ejemplo oficial de esta página.

**10. Pruebas.** Unitarias de los modelos (válidos, claves desconocidas, campos faltantes, botón con prompt y url a la vez, `data-status` transitorio), de la serialización (UTF-8 sin escapar, `type`, `id`, `data`), del servicio (secuencia completa, error a mitad, error antes del primer trozo, modelo espía) y de `POST /chat` (cabecera, primer y último evento, 422 y 503 intactos, el texto del usuario sigue sin ir al log). Una prueba de ida y vuelta: cada parte serializada se vuelve a validar con la unión `Part`.

## Risks / Trade-offs

- **Cambio incompatible del SSE** → no hay consumidor todavía (el frontend no existe); se documenta en README y en el spec.
- **Formas de `data-comparison_table` y `data-contact` inventadas aquí** → `solucion.md` no las fija; quedan escritas en el spec y en esta tabla, y el change del frontend las toma de aquí. Si el frontend necesita otra forma, se cambia en un change aparte antes de que un nodo las emita.
- **El protocolo cambia entre versiones mayores** → toda la forma de los eventos vive en `events.py` y la versión se confirma en la tarea 4.2.
- **Partes definidas pero nunca emitidas por un nodo** → es intencional (contrato primero); las pruebas las emiten a mano para que no sea código muerto sin cubrir.

## Migration Plan

1. Crear `api/contract/` con `parts.py` y `events.py` y sus pruebas.
2. Cambiar `ChatService` y `router.py`; borrar `sse.py`; reescribir sus pruebas.
3. Verificación completa y prueba a mano con `curl -N`.
4. Confirmar el formato contra la documentación del AI SDK fijado; README, `PATRON.md` y `pasos-app.md`.

Reversión: restaurar `sse.py` y las funciones de B8 y borrar `api/contract/`; no hay datos ni esquema.

## Open Questions

- ¿El frontend prefiere que `data-contact` lleve también el texto del mensaje de WhatsApp por separado? Se deja solo la `url` armada hasta que el change del frontend lo pida.
