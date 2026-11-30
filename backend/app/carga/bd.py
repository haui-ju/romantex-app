import psycopg
from pgvector.psycopg import register_vector

COLUMNAS_CALCULADAS = {("rag", "fragmentos"): {"embedding", "tsv"}}


def conectar(url: str) -> psycopg.Connection:
    conn = psycopg.connect(url)
    register_vector(conn)
    return conn


def columnas_cargables(conn: psycopg.Connection, esquema: str, tabla: str) -> list[str]:
    filas = conn.execute(
        "SELECT column_name FROM information_schema.columns WHERE table_schema = %s AND table_name = %s "
        "ORDER BY ordinal_position",
        [esquema, tabla],
    ).fetchall()
    calculadas = COLUMNAS_CALCULADAS.get((esquema, tabla), set())
    return [columna for (columna,) in filas if columna not in calculadas]


def llave_primaria(conn: psycopg.Connection, esquema: str, tabla: str) -> list[str]:
    filas = conn.execute(
        """
        SELECT a.attname
        FROM pg_index i
        JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY (i.indkey)
        WHERE i.indrelid = %s::regclass AND i.indisprimary
        ORDER BY array_position(i.indkey, a.attnum)
        """,
        [f"{esquema}.{tabla}"],
    ).fetchall()
    return [columna for (columna,) in filas]
