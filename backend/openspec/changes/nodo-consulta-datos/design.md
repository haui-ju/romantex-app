# Design

## Context

Ver `proposal.md`. `data_query ⇄ tools` (B14) admite tools registradas en `build_tools(behavior)`. `validate` y `execute` (B16) cubren el SQL. El loader ya llena `diccionario_datos` (1 vista, 27 columnas, 22 ejemplos) con embeddings de `EMBEDDING_MODEL`. `app` lee el diccionario; `sql_lector` solo `negocio`. El servidor hoy no se conecta a la base.

## Goals / Non-Goals

**Goals**
- Responder con datos reales sin que el modelo que redacta vea ni escriba SQL.
- Que cada paso se vea en LangSmith y se pueda medir aparte.

**Non-Goals**
- Pool de conexiones, caché, tarjetas, memoria y guardar el SQL.

## Decisions

**1. Dos modelos, como en `solucion.md`:** el que redacta pide `query_catalog(question)`; `SQL_MODEL` escribe el SQL con salida estructurada. Alternativa descartada: que el que redacta escriba el SQL en el argumento, que obliga a cargarle el diccionario en cada mensaje.

**2. Paquete `app/assistant/text_to_sql/`:** `models.py`, `dictionary.py` (consultas al diccionario), `generator.py` (prompt y modelo), `service.py` (generar → validar → ejecutar, hasta 3 intentos), `__main__.py` y `evaluation/`. La tool vive en `tools/catalog.py`.

**3. Recuperación:** embedding de la pregunta y distancia coseno en `diccionario_datos`. De las 1 o 2 tablas más cercanas van **todas** sus columnas: con 27, filtrarlas arriesga perder la necesaria y ahorra muy poco; `db.md` habla de columnas relevantes, se hará cuando haya más tablas. Los ejemplos son los 3 más cercanos.

**4. Reintentos en el servicio, no en el grafo:** el bucle es corto y lineal; cada intento envía el SQL anterior y su error. Una conexión caída no se reintenta.

**5. La tool nunca lanza por fallos esperables** (sin resultados, tres intentos, base caída): devuelve un texto que el modelo explica. Al modelo van hasta 30 filas.

**6. Registro condicional:** `build_tools(behavior, catalog)`; `catalog` es `None` si falta configuración o con `FAKE_LLM`. El log nombra las variables que faltan.

**7. Avance:** la tool emite `Progress` con `messages.querying_status`; `ChatService` ya lo convierte en `data-status`.

**8. Privacidad de logs:** no se escriben la pregunta ni el SQL; solo el número de intento y el tipo de error. El detalle está en LangSmith.

**9. Evaluación por resultados, no por texto del SQL:** se ejecutan referencia y generado y se comparan los valores clave. Alternativa descartada: comparar el SQL, que penaliza consultas equivalentes.

## Risks / Trade-offs

- **SQL correcto en forma y equivocado en sentido** → la evaluación lo mide; ejemplos y valores del diccionario lo reducen.
- **El modelo que redacta puede no llamar la tool o inventar** → el prompt lo exige y las reglas lo prohíben; se comprueba en LangSmith.
- **Más latencia** (embedding, SQL y redacción) → aviso de avance; la caché llega en B26.
- **Diccionario sin cargar o con otro modelo de embeddings** → la tool informa que no hay diccionario; el README explica cómo cargarlo.
- **El criterio de acierto puede dar por bueno un resultado con columnas de más** → es intencional: lo que importa es el conjunto de datos.

## Migration Plan

1. Configuración y comportamiento.
2. Diccionario, generador y servicio.
3. Tool, grafo y armado.
4. Comandos, evaluación, documentación y prueba real.

Reversión: quitar el paquete, la tool y las variables; la base no cambia.
