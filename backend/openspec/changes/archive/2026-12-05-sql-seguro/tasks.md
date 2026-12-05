# Tasks

## 1. Validador

- [x] 1.1 Agregar `sqlglot` con `uv add` y crear `app/assistant/sql/` con `models.py`, `errors.py` y `validator.py` para una sola consulta de lectura; probar consultas válidas (con `WITH`, unión y subconsultas) y los rechazos de escritura, estructura, varias sentencias, `INTO`, bloqueos y texto inválido, incluidos disfraces con comentarios y mayúsculas
- [x] 1.2 Limitar tablas a `negocio` y funciones a las conocidas; probar `chat.*`, `rag.*`, catálogos del sistema, tablas sin esquema, nombres de `WITH`, `pg_sleep`, `pg_read_file`, `set_config`, `query_to_xml` y las funciones normales de consulta
- [x] 1.3 Aplicar el `LIMIT` de 200; probar sin límite, menor, mayor, `ALL`, expresión y límite solo en una subconsulta

## 2. Ejecutor

- [x] 2.1 Agregar `sql_reader_database_url` a `ServerSettings` y crear `executor.py`; probar sin conexión configurada (nombra la variable) y, en integración, columnas y filas, columna inexistente, tiempo agotado, conexión caída y que ningún mensaje trae la contraseña
- [x] 2.2 Pruebas de integración de los permisos de `sql_lector` sin pasar por el validador: `INSERT`, `UPDATE`, `DELETE`, `DROP` y lectura de `chat`, comprobando que los datos no cambian

## 3. Comando y documentación

- [x] 3.1 Crear `__main__.py` (muestra el SQL que corre y las filas, o el motivo y código distinto de cero) y probarlo con un ejecutor inyectado
- [x] 3.2 Actualizar README (cómo probarlo, con ejemplos de ataque) y `PATRON.md`; verificar contra `infra/local` que los comandos documentados corren tal como están escritos

## 4. Verificación

- [x] 4.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY`) y confirmar con el resumen real que nada se omite
- [x] 4.2 Actualizar la fila B16 de `pasos-app.md` y verificar que el estado coincide con `openspec list`
