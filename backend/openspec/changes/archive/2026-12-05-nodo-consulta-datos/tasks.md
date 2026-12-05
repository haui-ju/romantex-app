# Tasks

## 1. Configuración y comportamiento

- [x] 1.1 Agregar `SQL_MODEL` y `DATABASE_URL_APP` (más `EMBEDDING_MODEL`) a `ServerSettings` y `.env.example`; probar valores por defecto y que las contraseñas no salen en `repr`
- [x] 1.2 Crear `behavior-agent/sql-prompt.md`, agregar `querying_status` a la política (`version: 5`) y actualizar `system-prompt.md`; probar archivos reales, ausente y vacío

## 2. Texto a SQL

- [x] 2.1 Crear `text_to_sql/models.py` y `dictionary.py` (tablas, columnas y 3 ejemplos por similitud); probar en integración con vectores fijos, incluido el diccionario vacío y la base caída
- [x] 2.2 Crear `generator.py` (salida estructurada, contexto e intento anterior); probar con un modelo falso lo que recibe
- [x] 2.3 Crear `service.py` (generar, validar, ejecutar, máximo 2 reintentos); probar éxito, corrección tras error, SQL de escritura, tres fallos y base caída, sin pregunta ni SQL en los logs

## 3. Agente

- [x] 3.1 Crear `tools/catalog.py` (`query_catalog`, 30 filas, sin resultados, fallos como texto, aviso de avance); probar cada caso
- [x] 3.2 Registrar la tool solo si está configurada, en `build_agent` y `studio.py`; probar cada variable faltante, `FAKE_LLM` y en `ChatService` el aviso y que ni el SQL ni las filas crudas llegan como texto

## 4. Comandos y evaluación

- [x] 4.1 Crear `text_to_sql/__main__.py` (SQL por intento y filas) y probarlo con un servicio inyectado
- [x] 4.2 Crear `evals/sql-cases.yaml` (al menos 20) y `text_to_sql/evaluation/` (criterio, informe y códigos de salida); probar el archivo real, el criterio y los códigos; verificar en integración que cada SQL de referencia corre

## 5. Documentación y verificación

- [x] 5.1 Actualizar README (variables, cómo cargar el diccionario, comandos) y `PATRON.md`; verificar que los comandos documentados corren tal como están escritos
- [x] 5.2 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY`) y confirmar con el resumen real que nada se omite
- [x] 5.3 Con OpenAI real y la base local: correr la evaluación y la del clasificador, preguntar por `POST /chat` y comprobar la traza en LangSmith; entregar el informe sin ajustar casos para mejorar la cifra
- [x] 5.4 Actualizar la fila B17 de `pasos-app.md` y verificar que el estado coincide con `openspec list`
