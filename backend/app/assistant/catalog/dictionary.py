"""Consultas al diccionario de datos: qué tablas y ejemplos se parecen a la pregunta (usuario app)."""

import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector_async

from .errors import CatalogUnavailable
from .models import ColumnInfo, DictionaryContext, ExampleInfo, TableInfo

MAX_TABLES = 2
MAX_EXAMPLES = 3
CONNECT_TIMEOUT_SECONDS = 5

_TABLES = """
SELECT id, esquema || '.' || nombre, descripcion FROM diccionario_datos.tablas
-- Una tabla recién editada aún no tiene vector: sigue siendo elegible, al final.
ORDER BY embedding IS NULL, embedding <=> %s LIMIT %s
"""
# Van todas las columnas de la tabla elegida: son pocas y filtrarlas arriesga perder la necesaria.
_COLUMNS = """
SELECT nombre, tipo, descripcion, valores_ejemplo, sinonimos FROM diccionario_datos.columnas
WHERE tabla_id = %s ORDER BY id
"""
# Un ejemplo sin vector no se puede comparar con la pregunta: entra tras `reembed`.
_EXAMPLES = """
SELECT pregunta, sql FROM diccionario_datos.ejemplos WHERE embedding IS NOT NULL
ORDER BY embedding <=> %s LIMIT %s
"""


async def _tables(conn: psycopg.AsyncConnection, vector: Vector) -> list[TableInfo]:
    found = await (await conn.execute(_TABLES, [vector, MAX_TABLES])).fetchall()
    tables = []
    for table_id, name, description in found:
        rows = await (await conn.execute(_COLUMNS, [table_id])).fetchall()
        columns = [
            ColumnInfo(name=n, type=t, description=d, example_values=values, synonyms=synonyms)
            for n, t, d, values, synonyms in rows
        ]
        tables.append(TableInfo(name=name, description=description, columns=columns))
    return tables


async def fetch_context(database_url: str, embedding: list[float]) -> DictionaryContext:
    vector = Vector(embedding)
    try:
        async with await psycopg.AsyncConnection.connect(database_url, connect_timeout=CONNECT_TIMEOUT_SECONDS) as conn:
            await register_vector_async(conn)
            tables = await _tables(conn, vector)
            rows = await (await conn.execute(_EXAMPLES, [vector, MAX_EXAMPLES])).fetchall()
    except psycopg.Error as error:
        # Sin el mensaje de la librería: puede traer el servidor y el usuario.
        raise CatalogUnavailable("No se pudo leer el diccionario de datos.") from error
    if not tables:
        raise CatalogUnavailable("El diccionario de datos está vacío: cárgalo con el loader.")
    return DictionaryContext(tables=tables, examples=[ExampleInfo(question=q, sql=s) for q, s in rows])
