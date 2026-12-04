import psycopg
from psycopg import sql

from ...database.queries import scalar
from .models import ColumnEntry, ExampleEntry, TableEntry


def recover_table_embeddings(conn: psycopg.Connection, table: TableEntry, columns: list[ColumnEntry]) -> None:
    """Reutiliza los embeddings guardados de lo que no cambió, para no volver a llamar al servicio."""
    row = conn.execute(
        "SELECT descripcion, embedding FROM diccionario_datos.tablas WHERE esquema = %s AND nombre = %s",
        [table.schema_name, table.name],
    ).fetchone()
    if row and row[0] == table.description:
        table.embedding = row[1]
    for column in columns:
        row = conn.execute(
            "SELECT c.tipo, c.descripcion, c.valores_ejemplo, c.sinonimos, c.embedding "
            "FROM diccionario_datos.columnas c JOIN diccionario_datos.tablas t ON t.id = c.tabla_id "
            "WHERE t.esquema = %s AND t.nombre = %s AND c.nombre = %s",
            [table.schema_name, table.name, column.name],
        ).fetchone()
        if row and tuple(row[:4]) == (column.type, column.description, column.example_values, column.synonyms):
            column.embedding = row[4]


def recover_example_embeddings(conn: psycopg.Connection, examples: list[ExampleEntry]) -> None:
    for example in examples:
        row = conn.execute(
            "SELECT embedding FROM diccionario_datos.ejemplos WHERE pregunta = %s", [example.question]
        ).fetchone()
        example.embedding = row[0] if row else None


def save_table(conn: psycopg.Connection, table: TableEntry, columns: list[ColumnEntry]) -> None:
    table_id = scalar(
        conn,
        sql.SQL(
            "INSERT INTO diccionario_datos.tablas (esquema, nombre, descripcion, embedding) VALUES (%s, %s, %s, %s) "
            "ON CONFLICT (esquema, nombre) DO UPDATE SET descripcion = EXCLUDED.descripcion, "
            "embedding = EXCLUDED.embedding RETURNING id"
        ),
        [table.schema_name, table.name, table.description, table.embedding],
    )
    # Se borran las columnas que ya no están descritas; las demás se actualizan.
    conn.execute(
        "DELETE FROM diccionario_datos.columnas WHERE tabla_id = %s AND nombre <> ALL(%s)",
        [table_id, [column.name for column in columns]],
    )
    for c in columns:
        conn.execute(
            "INSERT INTO diccionario_datos.columnas "
            "(tabla_id, nombre, tipo, descripcion, valores_ejemplo, sinonimos, embedding) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT (tabla_id, nombre) DO UPDATE SET "
            "tipo = EXCLUDED.tipo, descripcion = EXCLUDED.descripcion, valores_ejemplo = EXCLUDED.valores_ejemplo, "
            "sinonimos = EXCLUDED.sinonimos, embedding = EXCLUDED.embedding",
            [table_id, c.name, c.type, c.description, c.example_values, c.synonyms, c.embedding],
        )


def save_examples(conn: psycopg.Connection, examples: list[ExampleEntry]) -> None:
    conn.execute("DELETE FROM diccionario_datos.ejemplos WHERE pregunta <> ALL(%s)", [[e.question for e in examples]])
    for e in examples:
        # Un ejemplo existente conserva su embedding (la pregunta no cambió); solo se actualiza su SQL.
        updated = conn.execute(
            "UPDATE diccionario_datos.ejemplos SET sql = %s, tablas_usadas = %s WHERE pregunta = %s",
            [e.sql, e.tables_used, e.question],
        ).rowcount
        if not updated:
            conn.execute(
                "INSERT INTO diccionario_datos.ejemplos (pregunta, sql, tablas_usadas, embedding) "
                "VALUES (%s, %s, %s, %s)",
                [e.question, e.sql, e.tables_used, e.embedding],
            )
