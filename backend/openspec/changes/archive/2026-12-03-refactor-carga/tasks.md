## 1. Herramientas y configuración

- [x] 1.1 Agregar `pydantic` y `pydantic-settings` a las dependencias y `ruff` y `pyright` al grupo `dev` de `pyproject.toml`; configurar `[tool.ruff]` (línea de 120, reglas `E, F, I, UP, B, SIM, ANN`) y `[tool.pyright]` (modo `standard`, `app` y `tests`); `uv sync`
- [x] 1.2 Crear el esqueleto `app/loader/` con `errors.py` (todas las excepciones esperadas) y `settings.py` (`LoaderSettings` con `pydantic-settings`, mismas variables, `require()` con mensaje en español); prueba de settings en `tests/test_settings.py`

## 2. Base de datos, catálogo y embeddings

- [x] 2.1 Mover `bd.py` a `database/connection.py` y `database/introspection.py` (columnas cargables y llave primaria) sin cambiar el SQL
- [x] 2.2 Mover `origen.py`, `catalogo.py` a `catalog/` (`source.py`, `images.py`, `repository.py`, `service.py`) y sus pruebas a `tests/catalog/`
- [x] 2.3 Mover `vectores.py` y `embeddings.py` a `embeddings/` (`client.py`, `batching.py`, `repository.py`, `service.py`) y sus pruebas a `tests/embeddings/`; renombrar el vectorizador falso en `tests/support/fakes.py`

## 3. Diccionario con un YAML por tabla

- [x] 3.1 Crear `dictionary/tables/negocio.v_catalogo.yaml` y `dictionary/examples.yaml` con claves en inglés a partir de los YAML actuales (sin cambiar los textos) y borrar `diccionario/`
- [x] 3.2 Escribir `dictionary/models.py` (definiciones con `extra="forbid"` y entradas con su texto de embedding), `reader.py` (valida y envuelve los errores con el nombre del archivo) y pruebas de claves desconocidas, descripción ausente y nombre de archivo distinto
- [x] 3.3 Dividir `diccionario.py` en `view_inspector.py`, `repository.py` y `service.py`; mover las pruebas a `tests/dictionary/` y comprobar que `embedding_text()` coincide con los textos de antes
- [x] 3.4 Agregar `dictionary/comments.py` (`COMMENT ON` con `psycopg.sql`, en la misma transacción) y la prueba de que la vista y sus columnas quedan comentadas y que repetir el paso no llama al servicio de embeddings

## 4. Checkpointer, verificación, pasos y comando

- [x] 4.1 Mover `checkpointer.py` a `checkpointer/setup.py` y `verificacion.py` a `verification/` (`counts.py`, `embeddings.py`, `permissions.py`, `examples.py`, `service.py`) con sus pruebas
- [x] 4.2 Agregar `verification/comments.py` (compara `obj_description` y `col_description` con el YAML) y su prueba de comentario desactualizado
- [x] 4.3 Mover `pasos.py` a `steps.py` (`Step` como `StrEnum`) y `__main__.py` al comando nuevo, conservando mensajes y códigos de salida; migrar `test_cli` y `test_pasos`

## 5. Cierre

- [x] 5.1 Borrar `app/carga/`, renombrar el resto de las pruebas al inglés en carpetas espejo con `tests/support/`, y comprobar que no queda ningún identificador Python en español
- [x] 5.2 Pasar `uv run ruff check`, `uv run ruff format --check` y `uv run pyright` sin errores
- [x] 5.3 Ejecutar la suite completa contra `infra/local` (verificar con el resumen real: pasadas, omitidas, fallidas) y una carga `todo` con el vectorizador falso comparando los conteos de antes (20 telas, 200 variantes, 27 columnas, 22 ejemplos)
- [x] 5.4 Actualizar `backend/README.md` (comando `python -m app.loader`, estructura, variables, `ruff` y `pyright`) y revisar la referencia de `infra/local/README.md`
