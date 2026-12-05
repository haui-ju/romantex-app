import psycopg
from pgvector import Vector
from psycopg import sql

from .models import ColumnEntry, Pending, TableEntry, column_text, table_text

TABLES = "diccionario_datos.tablas"
COLUMNS = "diccionario_datos.columnas"
EXAMPLES = "diccionario_datos.ejemplos"

_COLUMNS_OF_TABLE = """
SELECT id, nombre, tipo, descripcion, valores_ejemplo, sinonimos, modo_valores
FROM diccionario_datos.columnas WHERE tabla_id = %s ORDER BY id
"""
# `xmin` cambia con cada actualización de la fila: sirve para no guardar el vector de un texto que ya cambió.
_PENDING_TABLES = """
SELECT id, xmin::text, esquema || '.' || nombre, descripcion FROM diccionario_datos.tablas
WHERE %s OR embedding IS NULL ORDER BY id
"""
_PENDING_COLUMNS = """
SELECT c.id, c.xmin::text, t.esquema || '.' || t.nombre,
       c.nombre, c.tipo, c.descripcion, c.valores_ejemplo, c.sinonimos, c.modo_valores
FROM diccionario_datos.columnas c JOIN diccionario_datos.tablas t ON t.id = c.tabla_id
WHERE %s OR c.embedding IS NULL ORDER BY c.id
"""
_PENDING_EXAMPLES = """
SELECT id, xmin::text, pregunta FROM diccionario_datos.ejemplos WHERE %s OR embedding IS NULL ORDER BY id
"""


def _column(row: tuple) -> ColumnEntry:
    fields = ("id", "name", "type", "description", "example_values", "synonyms", "values_mode")
    return ColumnEntry.model_validate(dict(zip(fields, row, strict=True)))


def tables(conn: psycopg.Connection) -> list[TableEntry]:
    found = conn.execute("SELECT id, esquema, nombre, descripcion FROM diccionario_datos.tablas ORDER BY id").fetchall()
    return [
        TableEntry(
            id=table_id,
            schema_name=schema,
            name=name,
            description=description,
            columns=[_column(row) for row in conn.execute(_COLUMNS_OF_TABLE, [table_id])],
        )
        for table_id, schema, name, description in found
    ]


def update_derived(conn: psycopg.Connection, column_id: int, type_: str, values: list[str] | None) -> None:
    """Escribe lo que sale de los datos; si nada cambió no toca la fila (y su vector se conserva)."""
    conn.execute(
        "UPDATE diccionario_datos.columnas SET tipo = %s, valores_ejemplo = %s "
        "WHERE id = %s AND (tipo IS DISTINCT FROM %s OR valores_ejemplo IS DISTINCT FROM %s::text[])",
        [type_, values, column_id, type_, values],
    )


def pending(conn: psycopg.Connection, force: bool) -> list[Pending]:
    """Las filas sin vector de las tres tablas; con `force`, todas."""
    rows = [
        Pending(table=TABLES, id=i, version=v, text=table_text(name, description))
        for i, v, name, description in conn.execute(_PENDING_TABLES, [force])
    ]
    rows += [
        Pending(table=COLUMNS, id=i, version=v, text=column_text(table, _column((i, *column))))
        for i, v, table, *column in conn.execute(_PENDING_COLUMNS, [force])
    ]
    rows += [
        Pending(table=EXAMPLES, id=i, version=v, text=question)
        for i, v, question in conn.execute(_PENDING_EXAMPLES, [force])
    ]
    return rows


def save_vectors(conn: psycopg.Connection, rows: list[Pending], vectors: list[list[float]]) -> int:
    """Guarda cada vector si su fila sigue igual que cuando se leyó; devuelve cuántos quedaron."""
    saved = 0
    for row, vector in zip(rows, vectors, strict=True):
        query = sql.SQL("UPDATE {} SET embedding = %s WHERE id = %s AND xmin::text = %s").format(
            sql.Identifier(*row.table.split("."))
        )
        saved += conn.execute(query, [Vector(vector), row.id, row.version]).rowcount
    return saved
