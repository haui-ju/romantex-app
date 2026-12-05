# Proposal

## Why

Hoy, ante «¿qué telas rojas tienen?», el asistente solo puede decir que no consulta el catálogo. Ya existen las piezas: el ciclo de tools (B14), el SQL seguro (B16) y el diccionario de datos cargado en la base. `solucion.md` §5 define el camino: recuperar tablas y ejemplos, generar el SQL, validarlo, ejecutarlo y redactar con el resultado.

## What Changes

- **Tool `query_catalog`:** el modelo que redacta le pasa la pregunta y recibe filas reales del catálogo.
- **Recuperación del diccionario:** por similitud de embeddings, las tablas relevantes con sus columnas y 3 ejemplos parecidos (usuario `app`).
- **Generación del SQL** con `SQL_MODEL` y un prompt propio (`behavior-agent/sql-prompt.md`); se valida y ejecuta con lo de B16, con **máximo 2 reintentos** que ven el error anterior.
- **Aviso «Consultando el catálogo…»** (`data-status`) mientras consulta.
- **Evaluación a mano** del Text-to-SQL: unas 20 preguntas con su SQL de referencia; informa el acierto.
- **Comando para probarlo:** `uv run python -m app.assistant.text_to_sql "pregunta"` muestra el SQL y las filas.
- **Configuración nueva:** `SQL_MODEL` y `DATABASE_URL_APP`; usa además `DATABASE_URL_SQL_LECTOR` y `EMBEDDING_MODEL`. Sin ellas el servidor arranca y el agente funciona como hoy, sin consultar.
- `system-prompt.md` deja de decir que no consulta el catálogo; `policy.yaml` pasa a `version: 5`.
- **Fuera de alcance:** tarjetas y tabla de productos (B20), búsqueda por similitud en las fichas (B18, B19), memoria (B23), guardar el SQL en `chat.ejecuciones` (B24), caché (B26).

## Capabilities

### New Capabilities
- `texto-a-sql`: responder preguntas del catálogo generando, validando y ejecutando SQL con apoyo del diccionario de datos.
- `evaluacion-texto-a-sql`: medir a mano el acierto de las consultas generadas.

### Modified Capabilities
- `agente-conversacional`: el camino de consulta dispone de la consulta al catálogo cuando está configurada.
- `comportamiento-agente`: incluye el prompt del SQL y el texto de avance de la consulta.

## Impact

- **Código:** nuevo `backend/app/assistant/text_to_sql/` y `assistant/tools/catalog.py`; cambian `assistant/agent/` (armado, grafo), `tools/registry.py`, `behavior/`, `common/settings.py`, `.env.example`; nuevo `evals/sql-cases.yaml`; README, `PATRON.md` y `pasos-app.md`.
- **Pruebas:** con modelos y embeddings falsos; de integración para el diccionario y la ejecución. CI no llama a OpenAI.
- **Dependencias y base:** sin cambios. Requiere la base local levantada, cargada y con el diccionario.
- **Costo:** una consulta suma un embedding y 1 a 3 llamadas a `SQL_MODEL`.
