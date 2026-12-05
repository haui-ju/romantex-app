# Design

## Context

- Medido en B25: una consulta nueva tarda ~13 s; de ellos ~10,5 s son embedding + generación de SQL (13 000 tokens de entrada) + base, antes del primer texto.
- `CatalogService.ask(question)` ya recibe la pregunta **completa** que redactó el modelo (la tool `query_catalog` lo exige), y `SearchService.search(query, filters, limit)` recibe la necesidad en positivo: las dos entradas son autocontenidas, por eso son seguras de cachear aunque el agente recuerde la conversación.
- Un mismo texto del cliente no sirve de clave: «Compáralas» o «¿y en azul?» significan cosas distintas según lo anterior. Por eso no se cachea la respuesta completa (decisión del usuario al proponer este change).
- El cliente de OpenAI (`openai`, bajo `langchain-openai`) ya reintenta errores pasajeros con espera creciente y respeta `Retry-After`; solo hay que fijar `max_retries` y `timeout` explícitos en cada cliente. Hoy `llm.py`, `catalog/factory.py` y `moderation/factory.py` crean sus clientes cada uno por su lado.
- `ContactService.link_for` llama a un modelo para resumir; si falla, ya cae al texto del cliente, pero tras esperar los reintentos. `build_whatsapp_url` arma el enlace sin modelo.
- El resumen de B25 dejó a `RunRecorder` (caja `telemetry`, nivel 0) como lugar donde se anota lo medido de la petición, y a `chat.ejecuciones.desde_cache` en `false`.

## Goals / Non-Goals

**Goals:**
- Repetir una pregunta no repite embedding, SQL ni base.
- Un fallo pasajero de OpenAI se absorbe; uno persistente deja una salida a un asesor.
- Poder ver en la fila de ejecución y en el log qué salió de la caché y qué se reintentó.

**Non-Goals:**
- Cachear la respuesta completa o el texto que redacta el modelo.
- Caché compartida entre tareas (Redis): cada tarea Fargate tiene la suya, como dice solucion.md.
- Reintentar a mitad de un stream ya empezado: si el corte llega con texto en camino, el cliente ve el error (el SDK reintenta solo antes de que empiece la respuesta).
- Evitar que dos peticiones idénticas simultáneas calculen las dos (sin «single flight»): cuesta una consulta de más, no un error.

## Decisions

**1. Caché de resultados de consulta, no de respuesta.** Se cachea `CatalogAnswer` (pregunta → SQL y filas) y la lista de `FabricMatch`. El modelo igual redacta (2-4 s), así que repetir una pregunta no es instantáneo, pero tampoco puede dar una respuesta equivocada. *Descartado:* respuesta completa por texto (riesgo real de servir «Compáralas» de otro contexto) y por texto + contexto (casi nunca acierta en un hilo largo; complejidad sin retorno).

**2. `TtlCache` propia de ~40 líneas en una caja `assistant/cache/` de nivel 0.** Un `dict` ordenado con (valor, vence_en), tope de entradas que descarta la más antigua al llenarse, y reloj inyectable (`clock: Callable[[], float]`, por defecto `time.monotonic`) para probar la expiración sin dormir. Corre dentro del lazo de eventos único: sin candados. *Descartado:* `cachetools` (dependencia para algo trivial) y `functools.lru_cache` (sin expiración y no sirve para funciones `async`).

**3. La clave es el texto normalizado.** `normalize_key(text)`: `casefold`, sin marcas de tilde (NFKD y quitar categoría `Mn`), espacios repetidos a uno, `strip`. «¿Qué telas ROJAS tienen?» y «que telas rojas tienen» comparten clave (se conserva la puntuación interna, no se intenta más). La búsqueda usa `(texto normalizado, filtros, límite)`; los filtros son un `BaseModel` con `model_dump_json()` estable. La caché guarda la clave textual, nunca el texto original.

**4. La caché vive dentro de cada servicio, no en la tool.** `CatalogService` y `SearchService` reciben una `TtlCache` opcional (`None` = sin caché, como en las pruebas existentes). Así las evaluaciones por línea de comandos tampoco se ven afectadas si no la pasan. Cada servicio, ante un acierto, llama a `current_recorder.get()` y anota `cache_hits += 1` (la caja `telemetry` ya es de nivel 0 y los servicios están por encima). *Descartado:* decorar las tools (el servicio es quien conoce lo que es cacheable: solo respuestas con `result`).

**5. Qué se guarda y qué no.** Catálogo: solo `CatalogAnswer` con `result is not None` (filas o «sin filas»: la ausencia de telas también es un dato estable). No se guardan intentos agotados ni `CatalogUnavailable`. Búsqueda: lista tal cual (incluida vacía); si el repositorio falla (`SearchUnavailable`) no se guarda. Las fichas de producto (`ProductService`) no se cachean: son una consulta por SKU, rápida y barata.

**6. `desde_cache` = alguna consulta de la petición salió de la caché.** `RunRecorder.cache_hits` (entero) y `build_execution` lo traduce a `desde_cache = cache_hits > 0`. «Todas» sería más fiel a «instantáneo», pero con el modelo redactando casi nunca valdría; «alguna» mide lo que importa para el informe: cuántas respuestas se beneficiaron de la caché.

**7. TTL y tamaño en `policy.yaml`.** `cache: {ttl_seconds: 3600, max_entries: 256}` en un modelo Pydantic `CachePolicy` (`ttl_seconds` entre 1 y 86 400; `max_entries` entre 1 y 10 000). El catálogo cambia por cargas manuales (`./dev.sh`/`load`), no en tiempo real: una hora de desfase es aceptable y es lo que fija solucion.md. Versión de la política 13. *Descartado:* variables de entorno (es política de comportamiento, no secreto ni infraestructura) y TTL por tipo de consulta (sin datos que lo justifiquen).

**8. Una sola fábrica de opciones de OpenAI.** `llm.py` expone `openai_options(settings) -> dict` (`api_key`, `max_retries`, `timeout`) y la usan `ChatOpenAI` (respuesta, clasificador, SQL), `OpenAIEmbeddings` y el `build_catalog`. `ServerSettings` suma `openai_max_retries` (0 a 5, por defecto 2; `OPENAI_MAX_RETRIES`) y `openai_timeout_seconds` (1 a 120, por defecto 30; `OPENAI_TIMEOUT_SECONDS`). Van en `.env` y `.env.example` (regla del proyecto). La moderación crea `AsyncOpenAI(max_retries=0, timeout=...)`: falla abierta y el siguiente modelo ya reintentará. *Descartado:* `with_retry()` de LangChain encima de los modelos (duplicaría esperas con las del SDK) y una librería de reintentos (`tenacity`).

**9. Ver los reintentos en el log.** El SDK escribe «Retrying request to /chat/completions in 0.4 seconds» en el logger `openai._base_client` (sin texto del cliente ni de la respuesta). `configure_logging` le agrega el mismo handler de `app` y lo sube a INFO, así que sale en JSON con `request_id` como las demás líneas. *Descartado:* escribir un callback propio (el SDK reintenta por debajo de LangChain y no lo avisa).

**10. Salida a WhatsApp cuando todo falla.** `ContactService.fallback_link(message)` arma el enlace con el mensaje del cliente y el motivo genérico, sin modelo (`link_for` lo reutiliza en su `except`). `ChatService` recibe el servicio de contacto opcional; en la rama de error, después del evento `error` y antes de `finish`, emite la parte `data-contact` si hay servicio. La respuesta fallida sigue sin guardarse (B24) ni medirse con fila (B25: solo la métrica `Errors`), así que el botón es solo del flujo en vivo. *Descartado:* guardar un mensaje del asistente con el botón (cambiaría la regla de B24 y el historial mostraría un fallo como respuesta).

## Risks / Trade-offs

- [Datos desfasados hasta una hora tras recargar el catálogo] → TTL de 1 h acordado; una recarga reinicia la tarea en producción, y en desarrollo `fastapi dev` reinicia solo al cambiar el código.
- [La caché crece con preguntas únicas] → tope de 256 entradas, descarta la más antigua; cada entrada son pocas filas de texto.
- [Reintentos alargan el peor caso: 3 intentos × 30 s] → el cliente ve los avisos de avance durante la espera; el timeout y los reintentos se bajan desde `.env` sin tocar código.
- [Cada tarea tiene su caché: con dos tareas el acierto baja] → asumido por solucion.md (caché en memoria dentro de la tarea).
- [El enlace de WhatsApp con el mensaje crudo puede incluir texto largo] → `build_whatsapp_url` ya lo recorta (`MAX_MESSAGE_CHARS`).
- [`current_recorder` desde los servicios es una dependencia oculta] → mismo patrón que B25; sin recolector (comandos, pruebas) simplemente no anota.

## Migration Plan

Sin migración de datos. Despliegue: reiniciar el servidor; `.env` sin las dos variables nuevas usa los valores por defecto. Retroceso: `cache.ttl_seconds: 1` casi apaga la caché y `OPENAI_MAX_RETRIES=0` apaga los reintentos, sin tocar código.
