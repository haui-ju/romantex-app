import psycopg
from psycopg import sql

from .models import ValuesMode


def table_exists(conn: psycopg.Connection, qualified_name: str) -> bool:
    row = conn.execute("SELECT to_regclass(%s) IS NOT NULL", [qualified_name]).fetchone()
    return bool(row and row[0])


def table_columns(conn: psycopg.Connection, qualified_name: str) -> list[tuple[str, str]]:
    """Columnas reales de la tabla o vista con su tipo, en el orden de la base."""
    return conn.execute(
        "SELECT attname, format_type(atttypid, atttypmod) FROM pg_attribute "
        "WHERE attrelid = %s::regclass AND attnum > 0 AND NOT attisdropped ORDER BY attnum",
        [qualified_name],
    ).fetchall()


def distinct_values(conn: psycopg.Connection, schema: str, table: str, column: str, mode: ValuesMode) -> list[str]:
    # Los nombres salen del diccionario, que se edita en la base: van como identificadores, nunca como texto SQL.
    name = sql.Identifier(column)
    source = sql.SQL("unnest({})").format(name) if mode is ValuesMode.DISTINCT_FROM_LIST else name
    query = sql.SQL("SELECT DISTINCT {source}::text FROM {table} WHERE {name} IS NOT NULL ORDER BY 1").format(
        source=source, table=sql.Identifier(schema, table), name=name
    )
    return [value for (value,) in conn.execute(query)]
