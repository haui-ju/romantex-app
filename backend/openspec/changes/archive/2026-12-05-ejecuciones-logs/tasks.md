# Tasks

## 1. Identificador por petición y logs JSON

- [x] 1.1 Crear `app/common/request_context.py` con el `ContextVar` del id y que `RequestLogMiddleware` lo fije y devuelva `X-Request-Id`. Verificación: prueba que `GET /health` trae la cabecera y que dos peticiones en paralelo no mezclan ids.
- [x] 1.2 Agregar `LOG_FORMAT` (`json`|`text`) a `ServerSettings`, `.env` y `.env.example`, y el `Formatter` JSON con el filtro del `request_id` en `app/common/logging.py`. Verificación: pruebas del formato JSON (campos, excepción sin romper el JSON, sin texto del cliente) y del formato `text`.
- [x] 1.3 Verificar el id dentro del streaming: una línea escrita por el agente durante `POST /chat` lleva el `request_id` de la cabecera. Verificación: prueba con el agente de prueba y `caplog`.

## 2. Recolector y costo

- [x] 2.1 Crear la caja `app/assistant/telemetry/` (nivel 0) con `RunRecorder`, su `ContextVar` y el callback que suma `usage_metadata` por modelo, y registrarla en `LEVELS` de `test_architecture.py`. Verificación: pruebas del callback con un modelo falso que reporta tokens.
- [x] 2.2 Que `query_catalog` entregue `answer.attempts` al recolector si existe. Verificación: prueba de la tool con y sin recolector.
- [x] 2.3 Agregar `pricing` a `policy.yaml` (versión 11, tabla vacía y comentario con el ejemplo), su modelo Pydantic y `app/api/executions/pricing.py` con el cálculo. Verificación: pruebas del escenario 1 000/500 tokens y del modelo sin precio.

## 3. Fila de ejecución

- [x] 3.1 Crear `app/api/executions/` con el modelo `Execution` y el repositorio `insert_execution` (SQL fijo con parámetros). Verificación: prueba de integración contra la base de pruebas, omitida sin base (como las demás).
- [x] 3.2 Hacer que `insert_message` devuelva el id y que `ConversationService.save` y `MessageStore` lo propaguen. Verificación: pruebas de conversaciones actualizadas.
- [x] 3.3 Armar y guardar la ejecución en `ChatService` (intención, telas, contacto, tiempos, SQL, tokens, costo); fabricar el `ExecutionStore` en `main.py` solo con base. Verificación: pruebas de los escenarios de la spec (consulta con tarjetas, contacto, moderación, SQL con reintento, fallo al guardar, respuesta fallida sin fila).

## 4. Métricas EMF

- [x] 4.1 Escribir `emit_metrics` con el formato EMF y llamarlo al terminar cada respuesta, también con error. Verificación: prueba que lee la línea JSON y comprueba `_aws`, dimensión `Intent`, métricas omitidas y `Errors`.

## 5. Cierre

- [x] 5.1 Actualizar `README.md`, `PATRON.md`, `solucion.md` (§ monitoreo y métricas) y `pasos-app.md`; correr ruff, pyright y la suite completa. Verificación: `uv run pytest -q`, `ruff check`, `pyright app` sin errores nuevos.
- [x] 5.2 Probar a mano con el servidor: un `curl` a `/chat` deja una fila en `chat.ejecuciones` y en el log salen la línea con `request_id` y la línea EMF con ese mismo `request_id`.
