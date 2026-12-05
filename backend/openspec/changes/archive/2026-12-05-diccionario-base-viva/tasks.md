# Tasks

## 1. Esquema

- [x] 1.1 Cambiar `db/03-diccionario-datos.sql` (embeddings opcionales, `modo_valores`, triggers, repetible); probar en integración cada caso que vacía o conserva el embedding y la ejecución sobre el esquema anterior sin perder filas

## 2. Semilla

- [x] 2.1 Generar `db/seed/diccionario-datos.sql` desde los YAML actuales y verificar que reproduce descripciones, sinónimos, `modo_valores` y los 22 ejemplos
- [x] 2.2 Hacer que `semilla` cargue el diccionario solo si está vacío; probar base nueva, catálogo ya cargado y diccionario con filas

## 3. Mantenimiento

- [x] 3.1 Extender `reembed` (refrescar tipos y valores, calcular pendientes de fichas y diccionario, comentarios; `--force`); probar con un embedder falso color nuevo, descripción editada, ejemplo insertado, nada pendiente y fallo del servicio
- [x] 3.2 Adaptar `verificar` (columnas, comentarios, pendientes, ejemplos) y probar cada problema
- [x] 3.3 Retirar el paso `diccionario`, su lector y `dictionary/`; ajustar la recuperación de B17 a los pendientes y la prueba de `sql-cases.yaml`; probar que `todo` sobre base vacía deja todo listo

## 4. Documentación

- [x] 4.1 README con la sección «Editar el diccionario» y el comando `uv run python -m app.loader reembed`, más `PATRON.md`; verificar que los comandos documentados corren tal como están escritos
- [x] 4.2 Actualizar `db.md` y `solucion.md` (la base manda, columna nueva, sin paso `diccionario`)

## 5. Verificación

- [x] 5.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY`) y confirmar con el resumen real que nada se omite
- [x] 5.2 En la base local: comparar el diccionario con los YAML, avisar de diferencias, aplicar los SQL, volver a sembrar, `reembed` y `verificar`; editar un sinónimo en la base y comprobar que sobrevive a `todo`
- [x] 5.3 Correr la evaluación del texto a SQL con OpenAI real y compararla con la de B17 (22/22)
- [x] 5.4 Actualizar `pasos-app.md` y verificar que el estado coincide con `openspec list`
