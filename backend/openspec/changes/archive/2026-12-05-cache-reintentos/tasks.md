# Tasks

## 1. Caché en memoria

- [x] 1.1 Crear la caja `app/assistant/cache/` (nivel 0, registrada en `LEVELS` de `test_architecture.py`) con `TtlCache` (expiración, tope, reloj inyectable) y `normalize_key`. Verificación: pruebas de acierto, vencimiento con reloj falso, descarte del más antiguo al llenarse, y normalización (mayúsculas, tildes, espacios).
- [x] 1.2 Agregar `cache` (`ttl_seconds`, `max_entries`) a `Policy` y a `policy.yaml` (versión 13). Verificación: pruebas del lector (valores por defecto, rangos inválidos nombrando el campo) y la prueba de los archivos reales.

## 2. Caché en la consulta y la búsqueda

- [x] 2.1 Que `CatalogService` use la caché (guarda solo respuestas con `result`) y anote el acierto en `RunRecorder.cache_hits`; conectarla en `build_catalog` con la política. Verificación: pruebas con fakes: misma pregunta dos veces no vuelve a generar SQL ni consultar la base, la normalización comparte clave, un intento agotado no se guarda, y sin caché funciona igual.
- [x] 2.2 Que `SearchService` use la caché con clave de necesidad + filtros + límite; conectarla en `build_search`. Verificación: pruebas: mismo texto con otro filtro no comparte resultado, un fallo no se guarda.
- [x] 2.3 Poner `desde_cache` en la fila de ejecución a partir de `cache_hits`. Verificación: prueba en `tests/api/chat` de una pregunta repetida (segunda fila con `desde_cache` verdadero, primera falso) y actualizar las pruebas del constructor de la fila.

## 3. Reintentos de OpenAI

- [x] 3.1 Agregar `OPENAI_MAX_RETRIES` y `OPENAI_TIMEOUT_SECONDS` a `ServerSettings`, `.env` y `.env.example`, y `openai_options` en `llm.py` usado por la respuesta, el clasificador, el SQL (`build_catalog`) y los embeddings; la moderación sin reintentos. Verificación: pruebas que construyen cada cliente y comprueban `max_retries` y `timeout` (y 0 en la moderación), y rangos inválidos de la configuración.
- [x] 3.2 Mostrar los reintentos del SDK en el log con el formato y el `request_id` de la app. Verificación: prueba que un cliente apuntando a un puerto cerrado deja una línea «Retrying request» en el log JSON con `request_id`, sin llamar a OpenAI.
- [x] 3.3 Agregar `ContactService.fallback_link` y que `ChatService` entregue la parte `data-contact` tras el evento de error. Verificación: pruebas: con servicio de contacto el flujo trae error, contacto con el mensaje del cliente y termina con `finish` de razón `error` sin historial ni fila; sin servicio, solo el error.

## 4. Cierre

- [x] 4.1 Actualizar `README.md`, `PATRON.md`, `solucion.md` (caché y tolerancia a fallos) y `pasos-app.md`; correr ruff, pyright y la suite completa. Verificación: `uv run pytest -q`, `ruff check`, `pyright app` sin errores nuevos.
- [x] 4.2 Probar a mano: repetir una pregunta deja `desde_cache` verdadero en `chat.ejecuciones` y baja el tiempo hasta el primer texto; con `OPENAI_BASE_URL` apuntando a un puerto cerrado el log muestra los reintentos y el cliente recibe el error y el botón de WhatsApp.
