import psycopg

from ...database.queries import dynamic_sql
from .models import ValuesMode


def table_columns(conn: psycopg.Connection, qualified_name: str) -> list[tuple[str, str]]:
    """Columnas reales de la tabla o vista con su tipo, en el orden de la base."""
    return conn.execute(
        "SELECT attname, format_type(atttypid, atttypmod) FROM pg_attribute "
        "WHERE attrelid = %s::regclass AND attnum > 0 AND NOT attisdropped ORDER BY attnum",
        [qualified_name],
    ).fetchall()


def distinct_values(conn: psycopg.Connection, qualified_name: str, column: str, mode: ValuesMode) -> list[str]:
    source = f"unnest({column})" if mode is ValuesMode.DISTINCT_FROM_LIST else column
    rows = conn.execute(
        dynamic_sql(f"SELECT DISTINCT {source}::text FROM {qualified_name} WHERE {column} IS NOT NULL ORDER BY 1")
    )
    return [value for (value,) in rows]
