import psycopg

# Columnas que la base calcula sola y que la carga no debe escribir.
COMPUTED_COLUMNS = {("rag", "fragmentos"): {"embedding", "tsv"}}


def loadable_columns(conn: psycopg.Connection, schema: str, table: str) -> list[str]:
    rows = conn.execute(
        "SELECT column_name FROM information_schema.columns WHERE table_schema = %s AND table_name = %s "
        "ORDER BY ordinal_position",
        [schema, table],
    ).fetchall()
    computed = COMPUTED_COLUMNS.get((schema, table), set())
    return [column for (column,) in rows if column not in computed]


def primary_key(conn: psycopg.Connection, schema: str, table: str) -> list[str]:
    rows = conn.execute(
        """
        SELECT a.attname
        FROM pg_index i
        JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY (i.indkey)
        WHERE i.indrelid = %s::regclass AND i.indisprimary
        ORDER BY array_position(i.indkey, a.attnum)
        """,
        [f"{schema}.{table}"],
    ).fetchall()
    return [column for (column,) in rows]
