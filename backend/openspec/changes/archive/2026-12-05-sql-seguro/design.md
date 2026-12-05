# Design

## Context

Ver `proposal.md`. `db/05-permisos.sql` da a `sql_lector` solo `SELECT` en `negocio`; `00-init.sh` le pone `default_transaction_read_only` y `statement_timeout = 3s`. El catálogo se consulta sobre todo por la vista `negocio.v_catalogo` (una fila por variante). El servidor no se conecta aún a la base. Las pruebas de integración usan una base temporal (`tests/support/database_env.py`).

## Goals / Non-Goals

**Goals**
- Dos candados independientes, cada uno con sus pruebas de ataque.
- Una pieza que B17 pueda llamar sin conocer los detalles.

**Non-Goals**
- Generar SQL, reintentar, pool de conexiones, caché y permisos nuevos en la base.

## Decisions

**1. Paquete `app/assistant/sql/`:** `models.py` (`ValidatedSql`, `QueryResult`), `errors.py` (`RejectedSql`, `SqlExecutionError`), `validator.py`, `executor.py` y `__main__.py`.

**2. Analizar con `sqlglot` (dialecto `postgres`)** y recorrer el árbol. Alternativa descartada: expresiones regulares, que no distinguen una palabra dentro de un texto de una sentencia y se esquivan con comentarios o mayúsculas.

**3. Lista de lo permitido, no de lo prohibido:** la raíz debe ser una consulta; no puede haber nodos de escritura en ningún nivel; cada tabla debe ser `negocio.*` o un nombre de `WITH` visible; las funciones que `sqlglot` no reconoce se rechazan, igual que las `pg_*` y las de información de sesión.

**4. Se ejecuta el SQL regenerado desde el árbol**, con el `LIMIT` ya puesto, no el texto original: lo que corre es exactamente lo que se revisó.

**5. `MAX_ROWS = 200`:** alcanza para todas las variantes del catálogo (unas 200). Es una constante, no una variable de entorno.

**6. El ejecutor recibe `ValidatedSql`**, que solo construye el validador, y abre una conexión corta con `read_only` además de lo que ya fuerza el rol. Una conexión por consulta es suficiente para este tráfico.

**7. Errores:** se guarda el mensaje principal de PostgreSQL (sin la cadena de conexión), útil para que B17 reintente; un fallo de conexión da un mensaje fijo.

**8. Configuración:** `ServerSettings.sql_reader_database_url` (`DATABASE_URL_SQL_LECTOR`, ya presente en `.env.example`), vacía por defecto.

## Risks / Trade-offs

- **El validador rechaza consultas legítimas** (una función poco común, una tabla sin `negocio.`) → el motivo es claro y el diccionario de datos de B17 pide escribir el esquema; la lista se amplía con una prueba.
- **`sqlglot` puede entender el SQL distinto que PostgreSQL** → se ejecuta el SQL regenerado y la base sigue negando escrituras y otros esquemas.
- **200 filas son muchas para el contexto del modelo** → B17 decide cuántas columnas pide y puede pedir menos filas.
- **La versión de `sqlglot` cambia el árbol entre versiones** → queda fijada en `uv.lock` y las pruebas de ataque lo detectan.

## Migration Plan

1. Dependencia, modelos y validador con sus ataques.
2. Configuración y ejecutor con pruebas de integración.
3. Comando y documentación.
4. Verificación.

Reversión: borrar el paquete, la variable del servidor y la dependencia; no hay datos ni esquema.
