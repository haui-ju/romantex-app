import psycopg

from ..database.queries import dynamic_sql, scalar
from ..embeddings.client import DIMENSIONS

TABLES_WITH_EMBEDDING = (
    "rag.fragmentos", "diccionario_datos.tablas", "diccionario_datos.columnas", "diccionario_datos.ejemplos",
)  # fmt: skip


def verify_embeddings(conn: psycopg.Connection) -> list[str]:
    problems = []
    for table in TABLES_WITH_EMBEDDING:
        bad = scalar(
            conn, dynamic_sql(f"SELECT count(*) FROM {table} WHERE vector_dims(embedding) <> %s"), [DIMENSIONS]
        )
        if bad:
            problems.append(f"{table}: {bad} filas sin embedding de {DIMENSIONS} dimensiones")
        if scalar(conn, dynamic_sql(f"SELECT count(*) FROM {table}")) == 0:
            problems.append(f"{table}: está vacía")
    return problems
