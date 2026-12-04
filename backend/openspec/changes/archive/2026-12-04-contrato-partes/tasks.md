## 1. Modelos del contrato

- [x] 1.1 Crear `app/api/contract/` con `parts.py`: modelos Pydantic (`extra="forbid"`) de la parte `text`, las cinco `data-*` con sus datos, el botón con exactamente uno de `prompt` o `url`, y la unión discriminada `Part`
- [x] 1.2 Crear `app/api/contract/events.py`: eventos del flujo (`start`, `start-step`, `text-start`, `text-delta`, `text-end`, parte de datos, `error`, `finish-step`, `finish`), `to_sse()` (UTF-8 sin escapar, `exclude_none`), `DONE` y la constante de la cabecera
- [x] 1.3 Probar los modelos (válidos, clave desconocida, campo faltante, botón inválido, `data-status` transitorio, ida y vuelta con `Part`) y la serialización de cada evento en `tests/api/contract/`

## 2. Usar el contrato en el chat

- [x] 2.1 Cambiar `ChatService` para emitir la secuencia `start` → `start-step` → `text-*` → `finish-step` → `finish` → `[DONE]`, con el cierre ordenado en el error (antes y después del primer trozo); borrar `api/chat/sse.py`
- [x] 2.2 Agregar la cabecera `x-vercel-ai-ui-message-stream: v1` en `router.py` y actualizar el docstring (ya no es provisional) y el comentario de `ChatRequest`
- [x] 2.3 Reescribir `tests/api/chat/test_service.py`, `test_sse.py` (pasa a `tests/api/contract/`) y `tests/api/test_endpoints.py` al formato nuevo: secuencia completa, cabecera, error a mitad y antes del primer trozo, 422 y 503 intactos, el texto del usuario fuera del log

## 3. Verificación

- [x] 3.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY`) y confirmar con el resumen real que nada se omite
- [x] 3.2 Probar a mano con `FAKE_LLM=true` y con OpenAI real: `curl -N` a `POST /chat` muestra los eventos y la cabecera; una pregunta larga llega por `text-delta`; comprobar el 422 y el 503

## 4. Documentación y formato oficial

- [x] 4.1 Actualizar README (formato del flujo con un ejemplo corto), `PATRON.md` (`api/contract/` en el árbol y en «Dónde nace cada pieza») y `pasos-app.md` (B10; corregir la nota que menciona `app/contract/` y `request.py`)
- [x] 4.2 Confirmar los nombres de evento y de campos contra la documentación del AI SDK en la versión fijada (v7) y corregir `events.py` solo si difieren
