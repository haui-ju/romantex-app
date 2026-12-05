import psycopg

from ....common.database import EMBEDDING_DIMENSIONS
from ...database.queries import dynamic_sql, scalar

FRAGMENTS = "rag.fragmentos"
TABLES_WITH_EMBEDDING = (
    FRAGMENTS, "diccionario_datos.tablas", "diccionario_datos.columnas", "diccionario_datos.ejemplos",
)  # fmt: skip


def verify_embeddings(conn: psycopg.Connection) -> list[str]:
    problems = []
    for table in TABLES_WITH_EMBEDDING:
        # Una fila puede estar sin vector (recién insertada o con el texto editado): `reembed` la completa.
        missing = scalar(conn, dynamic_sql(f"SELECT count(*) FROM {table} WHERE embedding IS NULL"))
        if missing:
            rows = "fragmentos" if table == FRAGMENTS else "filas"
            problems.append(f"{table}: {missing} {rows} sin vector; ejecuta `reembed`")
        bad = scalar(
            conn,
            dynamic_sql(f"SELECT count(*) FROM {table} WHERE vector_dims(embedding) <> %s"),
            [EMBEDDING_DIMENSIONS],
        )
        if bad:
            problems.append(f"{table}: {bad} filas sin embedding de {EMBEDDING_DIMENSIONS} dimensiones")
        if scalar(conn, dynamic_sql(f"SELECT count(*) FROM {table}")) == 0:
            problems.append(f"{table}: está vacía")
    return problems
