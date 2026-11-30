# Tasks

> Rutas relativas a `project/app/backend/`. Python 3.12 con uv; las dependencias se agregan con `uv add`. Las pruebas de integración usan la base de `infra/local` (`./dev.sh up`) y se omiten si no responde. Código limpio: sin comentarios que repitan el código ni código sin uso.

## 1. Proyecto

- [x] 1.1 Crear `pyproject.toml` y `uv.lock` (si no existen; si ya los creó `contrato-partes`, usar `uv add`) con psycopg 3 (binary), pgvector, openai, langgraph-checkpoint-postgres y PyYAML, más pytest como dependencia de desarrollo, y el paquete `app/carga/` con `__main__.py` y los subcomandos `catalogo`, `embeddings`, `diccionario`, `checkpointer`, `verificar` y `todo`. Verificar: `uv run python -m app.carga --help` lista los seis subcomandos.
- [x] 1.2 Implementar la configuración desde el entorno (`DATABASE_URL_CARGA`, `DATABASE_URL_SQL_LECTOR`, `OPENAI_API_KEY`, `CDN_BASE_URL` opcional y `CATALOGO_DIR` con `../data/salida` por defecto), con errores que nombran la variable que falta. Verificar: pruebas con una variable ausente, otra presente y los valores por defecto.
- [x] 1.3 Crear las pruebas de integración base: un `conftest.py` que, con `DATABASE_URL_ADMIN`, crea la base temporal `romantex_test` con la extensión `vector`, los cuatro esquemas con `carga` como dueño y el `USAGE` de `infra/init/00-init.sh`, la entrega a las pruebas y la elimina al terminar; si la base no responde, omite las pruebas marcadas `integracion`. Verificar: con la base arriba la fixture crea y borra `romantex_test`; con la base abajo las pruebas se omiten con el motivo.

## 2. SQL de la base (`esquema-bd`)

- [x] 2.1 Escribir `db/01-negocio.sql` (`-- usuario: carga`): las ocho tablas con sus restricciones, los índices de `db.md` §4.1 y `CREATE OR REPLACE VIEW negocio.v_catalogo` con las columnas de `db.md`. Verificar: ejecutarlo dos veces sobre la base de pruebas sin errores, y pruebas que rechazan una combinación tela-color repetida y un `hex` inválido.
- [x] 2.2 Escribir `db/02-rag.sql` y `db/03-diccionario-datos.sql`: `documentos` (`tela_id` único), `fragmentos` con `vector(1536)`, `tsv` generado en español, índices HNSW (coseno), GIN y btree, y las tres tablas del diccionario con sus índices HNSW. Verificar: segunda ejecución sin errores; una prueba inserta un fragmento sin `tsv` y comprueba que se calcula, y rechaza un segundo documento de la misma tela.
- [x] 2.3 Escribir `db/04-chat.sql`: `conversaciones`, `mensajes` (identidad) y `ejecuciones` con sus restricciones, y la conversación `id = 1` con `ON CONFLICT DO NOTHING`. Verificar: dos ejecuciones dejan una sola conversación; una ejecución con `mensaje_id` inexistente se rechaza.
- [x] 2.4 Escribir `db/05-permisos.sql` con la matriz de `db.md` §5.2 y los privilegios por defecto de `carga` en `chat` (tablas y secuencias). Verificar con pruebas que conectan como cada usuario: `app` lee `v_catalogo` y no puede borrar de `telas`; `sql_lector` lee `v_catalogo` y no ve `chat.mensajes`; una tabla creada después por `carga` en `chat` es accesible para `app`.
- [x] 2.5 Escribir la prueba que compara las columnas, tipos y llaves primarias creados en la base de pruebas con las tablas de `db.md` §4 (parseando el archivo), y la prueba de idempotencia que ejecuta los cinco SQL dos veces. Verificar: las dos pruebas pasan y fallan si se cambia un tipo en un SQL.

## 3. Carga del catálogo (`carga-catalogo`)

- [x] 3.1 Implementar la validación del origen: existen los diez CSV y sus encabezados coinciden con las columnas de `db.md` (menos `embedding` y `tsv` en `rag`). Verificar: pruebas con un CSV ausente y con un encabezado distinto, que nombran el archivo y no tocan la base.
- [x] 3.2 Implementar `catalogo`: carga de las ocho tablas de `negocio` y de `rag.documentos` con `COPY` a tabla temporal y `INSERT … ON CONFLICT DO UPDATE`, en orden de dependencia y en una transacción, anteponiendo `CDN_BASE_URL` a las rutas de imagen. Verificar con pruebas de integración y los CSV reales: 20 telas, 200 variantes y 20 documentos; dos cargas seguidas dejan los mismos conteos y no tocan `chat`; con y sin `CDN_BASE_URL` la URL guardada es la esperada; una tela nueva se agrega sin alterar las demás.

## 4. Embeddings (`embeddings`)

- [x] 4.1 Implementar el cliente de embeddings (modelo fijo `text-embedding-3-small`, lotes de 100, dimensión 1536) detrás de una función que las pruebas reemplazan por vectores falsos deterministas, y la validación de `OPENAI_API_KEY` antes de escribir. Verificar: pruebas de lotes (250 textos → 3 llamadas), de dimensión y de la clave ausente.
- [x] 4.2 Implementar `embeddings` para `rag.fragmentos`: por documento, si el hash coincide y están sus cuatro fragmentos no hace nada; si no, reemplaza sus fragmentos con vectores nuevos en una transacción. Verificar con embeddings falsos: 80 fragmentos con vector de 1536 dimensiones; la segunda ejecución no llama al servicio; cambiar el texto de una tela recalcula solo sus 4 fragmentos; un error a mitad no deja fragmentos parciales de ningún documento.

## 5. Diccionario (`diccionario-datos`)

- [x] 5.1 Escribir `diccionario/v_catalogo.yaml` (descripción de la vista y, por columna, significado y sinónimos) y `diccionario/ejemplos.yaml` con unos 20 ejemplos pregunta → SQL que cubran color, uso, mascotas, exterior, precio, stock, composición, ancho y comparaciones. Verificar: una prueba comprueba que toda columna de `v_catalogo` está descrita y que no hay columnas descritas inexistentes.
- [x] 5.2 Implementar `diccionario`: tipos desde el catálogo de PostgreSQL, valores cerrados (`familia`, `tono`, `tipo_tejido`, `usos`) desde la base, y escritura de `tablas`, `columnas` y `ejemplos` con embeddings, reutilizando el de las filas cuyo texto no cambió y borrando las que ya no están en las definiciones. Verificar con embeddings falsos: los valores de `familia` son los de `negocio.colores`; la segunda ejecución no llama al servicio ni duplica filas; quitar un ejemplo del YAML lo borra.
- [x] 5.3 Implementar `verificar`: cada SQL de ejemplo corre con `sql_lector` y devuelve al menos una fila, y comprueba los conteos, que ninguna tabla de embeddings tenga vectores vacíos y la matriz de permisos con `has_table_privilege`. Verificar: pasa sobre la base cargada; con un ejemplo que escribe o consulta otro esquema falla nombrando la pregunta.

## 6. Checkpointer y comando

- [x] 6.1 Implementar `checkpointer`: `setup()` de `langgraph-checkpoint-postgres` con `carga` y `search_path=chat`. Verificar: existen las cuatro tablas `checkpoint*` en `chat`, `app` puede leerlas y escribir en ellas, y una segunda ejecución no falla.
- [x] 6.2 Implementar `todo` (`catalogo`, `embeddings`, `diccionario`, `checkpointer`, `verificar`) y mensajes de salida breves por paso, con código de salida distinto de cero ante un error. Verificar: con embeddings falsos recorre los cinco pasos sobre la base de pruebas y termina con código 0.

## 7. Integración y cierre

- [x] 7.1 Recorrido real con la base local y una API key: `./dev.sh reset`, `uv run python -m app.carga todo` y `verificar`. Verificar: 20 telas, 200 variantes, 20 documentos y 80 fragmentos con embedding; el diccionario completo; los SQL de ejemplo corren con `sql_lector`; una búsqueda por similitud con «tela para sofá con mascotas» devuelve primero fragmentos de telas con `apto_mascotas`; una segunda ejecución de `todo` no llama a OpenAI.
- [x] 7.2 Escribir `README.md` del backend (variables, orden de ejecución y qué hace cada subcomando) y agregar a `infra/local/README.md` la variable `DATABASE_URL_CARGA` y los pasos de carga. Verificar: seguir el README desde una base vacía hasta la verificación.
- [x] 7.3 Repasar el código: sin comentarios redundantes, imports ni código sin uso, y `uv run pytest` en verde. Verificar: la suite completa pasa y una revisión de cada módulo no encuentra nada que sobre.

## Workflow follow-up

- Archivar con `/opsx:archive base-de-datos` desde `project/app/backend`.
- Siguiente: `contrato-partes` y `chat-streaming`; `api-agente` usa estas tablas y crea el `Dockerfile`.
