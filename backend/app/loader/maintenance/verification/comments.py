from pathlib import Path

import psycopg

from ..dictionary import reader


def verify_comments(conn: psycopg.Connection, directory: Path = reader.DICTIONARY_DIR) -> list[str]:
    """Compara los comentarios de la base con las descripciones del YAML."""
    problems = []
    for table in reader.read_tables(directory):
        name = table.qualified_name
        row = conn.execute("SELECT obj_description(%s::regclass, 'pg_class')", [name]).fetchone()
        if row is None or row[0] != table.description:
            problems.append(f"{name}: el comentario no coincide con el diccionario")
        for column_name, column in table.columns.items():
            row = conn.execute(
                "SELECT col_description(%s::regclass, a.attnum) FROM pg_attribute a "
                "WHERE a.attrelid = %s::regclass AND a.attname = %s",
                [name, name, column_name],
            ).fetchone()
            if row is None or row[0] != column.description:
                problems.append(f"{name}.{column_name}: el comentario no coincide con el diccionario")
    return problems
