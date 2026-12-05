# Proposal

## Why

Hoy no hay forma de saber cómo le fue al asistente: cuánto tardó, qué intención detectó, qué SQL generó, cuántos tokens gastó. `chat.ejecuciones` (db.md) existe pero nadie la llena, y los logs son líneas de texto sin un identificador que una las de una misma petición. Los indicadores del informe (capítulos 5 y 6) y el consumo de OpenAI salen de esa tabla, y CloudWatch necesita logs JSON y métricas para el monitoreo desplegado.

## What Changes

- Cada respuesta del asistente guardada en `chat.mensajes` deja una fila en `chat.ejecuciones`: intención, último SQL generado y si funcionó, reintentos del SQL, telas mostradas, si derivó a WhatsApp, milisegundos hasta el primer texto y totales, modelo de la respuesta, tokens de entrada y salida y costo en dólares.
- Los logs pasan a una línea JSON (`LOG_FORMAT=json`, texto con `LOG_FORMAT=text` para trabajar en la terminal) con un `request_id` por petición; el mismo id vuelve al cliente en la cabecera `X-Request-Id`.
- Al terminar cada respuesta se escribe una línea de métricas en formato embebido de CloudWatch (EMF): latencia, primer texto, tokens, costo y errores, con la intención como dimensión.
- El precio por millón de tokens de cada modelo va en `behavior-agent/policy.yaml` (versión 11). Un modelo sin precio deja `costo_usd` en NULL: no se inventan precios.
- `insert_message` devuelve el `id` de la fila para enlazar la ejecución con el mensaje del asistente.
- Las respuestas que fallan no tienen mensaje del asistente (B24), así que no tienen fila: el fallo queda en el log y en la métrica `Errors`.
- `desde_cache` queda en `false`: lo llena B26.

## Capabilities

### New Capabilities
- `registro-ejecuciones`: qué se mide y se guarda en `chat.ejecuciones` por cada respuesta, y cómo se calcula el costo.
- `logs-metricas`: logs JSON con identificador por petición y métricas EMF para CloudWatch.

### Modified Capabilities

## Impact

- Código: `app/common/logging.py` (formato JSON, id por petición), nuevo `app/common/request_context.py`, nuevo `app/api/executions/` (modelo, precio, recolector, repositorio), `app/api/chat/service.py`, `app/api/conversations/repository.py` y `service.py`, `app/assistant/tools/query_catalog.py` (informa el SQL al recolector), `app/main.py`.
- Configuración: `LOG_FORMAT` en `.env` y `.env.example`; `pricing` en `policy.yaml`.
- Sin dependencias nuevas. Sin cambios en el contrato de eventos SSE ni en la base (la tabla ya existe en `db/04-chat.sql`).
