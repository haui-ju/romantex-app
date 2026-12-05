# Design

## Context

- `ChatService.stream_events` ya conoce casi todo lo que `chat.ejecuciones` pide: las tarjetas y el contacto que salen del grafo, el momento del primer texto y el final. Lo que no conoce son la intención, el SQL, los reintentos, los tokens y el modelo.
- La intención sale del nodo que emite el texto (`metadata["langgraph_node"]`, ya usado en `_run`): `REPLY_NODES` mapea intención → nodo, y `moderated` es el rechazo.
- El SQL y sus intentos viven dentro de `CatalogService.ask` (`CatalogAnswer.attempts`); la tool `query_catalog` es quien lo recibe.
- Los tokens los reporta cada llamada al modelo (`usage_metadata` del `AIMessage`), también las del clasificador, el generador de SQL y el extractor de preferencias.
- `chat.mensajes.id` es la clave de `chat.ejecuciones.mensaje_id`; hoy `insert_message` no lo devuelve.
- `RequestLogMiddleware` ya es ASGI puro y ve toda petición; los logs usan `logging` estándar con `app.*` como raíz.

## Goals / Non-Goals

**Goals:**
- Una fila por respuesta con los campos de db.md, calculada sin llamadas extra al modelo.
- Un `request_id` presente en cada línea de log de la petición, también dentro del streaming.
- Una línea EMF por respuesta que CloudWatch convierta en métricas sin código extra de AWS.

**Non-Goals:**
- Caché y `desde_cache` verdadero (B26), reintentos de OpenAI (B26).
- Panel de CloudWatch, alarmas y retención de logs (infraestructura, capítulo 5).
- Filas para respuestas fallidas: sin mensaje del asistente no hay a qué enlazar (B24 no guarda respuesta incompleta). Queda en el log y en `Errors`.
- Un SDK de métricas (`aws-embedded-metrics`): el formato es un JSON simple y no justifica la dependencia.

## Decisions

**1. El `request_id` va en un `ContextVar`, fijado por el middleware.** `request_context.py` expone `request_id: ContextVar[str]`; `RequestLogMiddleware` lo fija con `uuid4().hex[:12]` al entrar y lo agrega como cabecera `X-Request-Id` en `http.response.start`. Un filtro de `logging` lo copia a cada registro. Un `ContextVar` sobrevive a `await` y a las tareas que crea LangGraph (copian el contexto), y el streaming corre dentro de la misma llamada ASGI. *Descartado:* pasar el id como argumento por todas las capas (ensucia cada firma) y generarlo en el router (no cubriría las líneas de acceso ni `/health`).

**2. JSON con un `Formatter` propio de ~25 líneas, sin librería.** Campos: `time` (ISO 8601 UTC), `level`, `logger`, `message`, `request_id` y `exc` si hay excepción. `LOG_FORMAT` (`json` | `text`, por defecto `json`) vive en `.env` y `.env.example`. *Descartado:* `python-json-logger` (dependencia para algo trivial).

**3. EMF como un registro con un campo `emf`.** `emit_metrics` llama a `logging.getLogger("app.metrics").info("métricas", extra={"emf": payload})`. El formatter JSON, si el registro trae `emf`, escribe ese objeto tal cual (con su bloque `_aws`) y no el formato normal; CloudWatch Logs reconoce el bloque y crea las métricas. En `LOG_FORMAT=text` se escribe como texto legible. El payload: `_aws.Timestamp` (ms), `CloudWatchMetrics: [{Namespace: "Romantex/Asistente", Dimensions: [["Intent"]], Metrics: [...]}]`, `Intent` y los valores. Métricas sin valor se omiten. Para una respuesta fallida la intención puede no conocerse: la dimensión es `sin_clasificar`.

**4. Un recolector por petición, `RunRecorder`, en `app/api/executions/`.** Objeto mutable que junta lo que no está en el stream: tokens por modelo y las consultas SQL. `ChatService` lo crea, lo fija en un `ContextVar` (`current_recorder`) y lo pasa al agente como *callback* (`AsyncCallbackHandler.on_llm_end` suma `usage_metadata` y anota el `model_name`). La tool `query_catalog` pide `current_recorder.get(None)` y le entrega `answer.attempts`. Como el objeto es el mismo en todas las tareas, lo que se anota dentro de un nodo se ve desde `ChatService`. *Descartado:* devolver el SQL en el artefacto de la tool (el artefacto está pensado para el cliente y lo guardan las tarjetas) y leer los tokens de LangSmith (solo con la traza encendida y de pago).
La capa: `executions` está en `api`, por encima de `assistant`; `query_catalog` (assistant/tools) no puede importarla. Por eso `RunRecorder` y su `ContextVar` viven en un módulo pequeño de más bajo nivel, `app/assistant/telemetry/` (nueva caja nivel 0, sin dependencias), y `api/executions` solo lo usa para armar la fila. Se agrega a `LEVELS` en `test_architecture.py`.

**5. La fila se arma con un modelo Pydantic `Execution` y el costo con `Pricing`.** `Execution` replica las columnas (nombres en español, igual que la tabla). `Pricing` viene de `policy.yaml` → `pricing: {<modelo>: {input_per_million, output_per_million}}`, validado al arrancar. `costo_usd = Σ tokens/1e6 × precio` por modelo, redondeado a 6 decimales (la columna es `numeric(10,6)`); un modelo sin precio da `None` para todo el costo. La tabla de precios arranca vacía: los precios de `gpt-6-luna` no están en el repo y no se inventan; hasta que se llenen, `costo_usd` es NULL y las demás columnas funcionan. La política sube a la versión 11.

**6. Qué se guarda de la consulta SQL.** Si hubo varias `query_catalog` en la petición, la última (`sql_generado` = SQL del último intento, `sql_ok` = si ese intento devolvió resultado, `reintentos` = intentos − 1). Es lo que explica la respuesta final; el detalle de las anteriores queda en LangSmith.

**7. `ms_primer_evento` mide el primer texto, no el primer evento SSE.** El evento `start` sale al instante y no dice nada del asistente. Se mide desde que `stream_events` empieza hasta el primer `text-delta`. Si no hubo texto (solo botón de contacto) queda NULL. `ms_total` llega hasta antes del evento `finish`.

**8. El mensaje del asistente devuelve su id.** `insert_message` hace `INSERT … RETURNING id` y devuelve el entero; `MessageStore.save` devuelve `int | None`. `ChatService` guarda la ejecución con un segundo protocolo `ExecutionStore.save(message_id, execution)`. Ambos tropiezos se registran por tipo de error, igual que B24. La ejecución se guarda justo después del mensaje del asistente y antes de `finish`, así el cliente no espera de más: ya recibió todo el contenido.

**9. La intención sale del nodo que habló.** `ChatService._run` ya recibe el nodo en cada trozo; se anota el primer nodo de `STREAMED_NODES` visto. `moderated` → `fuera_de_tema`. Si no habló ningún nodo de respuesta (sin texto), se usa `contacto` si hubo botón de contacto; si no, `fuera_de_tema`. Las tablas de db.md no permiten otro valor.

## Risks / Trade-offs

- [El recolector por `ContextVar` es "magia" que oculta una dependencia] → vive en una caja de nivel 0 con un solo uso en tools; si no hay recolector (pruebas de la tool, evaluaciones) la tool funciona igual (`get(None)`).
- [Los tokens de llamadas que no pasan por `config`, como el extractor de preferencias, quedarían fuera] → el callback se pasa en el `config` de `astream`, que LangGraph propaga a todas las llamadas de los nodos, y el SQL generator y el extractor corren dentro de nodos/tools. Una prueba lo confirma con modelos falsos que reportan tokens.
- [`costo_usd` NULL hasta que se llenen los precios] → es visible: una prueba y el README lo dicen; mejor NULL que un costo falso.
- [Una fila por respuesta, no por intento fallido] → las respuestas fallidas se miden con `Errors` en EMF; el informe calcula la tasa de error con esa métrica.
- [`ContextVar` y respuestas SSE largas] → el contexto de la petición vive mientras el generador de la respuesta; una prueba con dos peticiones en paralelo comprueba que no se mezclan.

## Migration Plan

Sin migración de datos: `chat.ejecuciones` ya existe. Despliegue: reiniciar el servidor; con `LOG_FORMAT` ausente los logs pasan a JSON (en desarrollo, `LOG_FORMAT=text`). Retroceso: `LOG_FORMAT=text` devuelve el formato anterior; las filas ya guardadas no estorban.
