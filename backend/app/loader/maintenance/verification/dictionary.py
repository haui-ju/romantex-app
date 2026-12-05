import psycopg

from ..dictionary import repository, view_inspector
from ..dictionary.models import TableEntry

_TABLE_COMMENT = "SELECT obj_description(%s::regclass, 'pg_class')"
_COLUMN_COMMENT = (
    "SELECT col_description(%s::regclass, a.attnum) FROM pg_attribute a "
    "WHERE a.attrelid = %s::regclass AND a.attname = %s"
)


def _verify_table(conn: psycopg.Connection, table: TableEntry) -> list[str]:
    name = table.qualified_name
    if not view_inspector.table_exists(conn, name):
        return [f"{name}: el diccionario la describe pero no existe"]
    real = {column for column, _ in view_inspector.table_columns(conn, name)}
    described = {column.name: column for column in table.columns}
    problems = [f"{name}.{column}: falta describirla en el diccionario" for column in sorted(real - set(described))]
    problems += [
        f"{name}.{column}: el diccionario la describe pero no existe" for column in sorted(set(described) - real)
    ]
    comment = conn.execute(_TABLE_COMMENT, [name]).fetchone()
    if comment is None or comment[0] != table.description:
        problems.append(f"{name}: el comentario no coincide con el diccionario; ejecuta `reembed`")
    for column in sorted(real & set(described)):
        comment = conn.execute(_COLUMN_COMMENT, [name, name, column]).fetchone()
        if comment is None or comment[0] != described[column].description:
            problems.append(f"{name}.{column}: el comentario no coincide con el diccionario; ejecuta `reembed`")
    return problems


def verify_dictionary(conn: psycopg.Connection) -> list[str]:
    """El diccionario describe exactamente las columnas reales y los comentarios de la base coinciden con él."""
    return [problem for table in repository.tables(conn) for problem in _verify_table(conn, table)]
