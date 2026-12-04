import psycopg
from psycopg import sql

from ...database.queries import scalar

PRIVILEGES = ("SELECT", "INSERT", "UPDATE", "DELETE")
SCHEMAS = ("negocio", "rag", "diccionario_datos", "chat")


def expected_privileges(is_app: bool, schema: str) -> set[str]:
    """`app` lee todo y escribe en `chat`; el usuario de solo lectura solo lee `negocio` (db.md §5.2)."""
    if is_app:
        return set(PRIVILEGES) if schema == "chat" else {"SELECT"}
    return {"SELECT"} if schema == "negocio" else set()


def verify_permissions(conn: psycopg.Connection, app_user: str, sql_reader_user: str) -> list[str]:
    tables = conn.execute(
        "SELECT table_schema, table_name FROM information_schema.tables WHERE table_schema = ANY(%s) ORDER BY 1, 2",
        [list(SCHEMAS)],
    ).fetchall()
    problems = []
    for user, is_app in ((app_user, True), (sql_reader_user, False)):
        for schema, table in tables:
            expected = expected_privileges(is_app, schema)
            for privilege in PRIVILEGES:
                has = scalar(
                    conn, sql.SQL("SELECT has_table_privilege(%s, %s, %s)"), [user, f"{schema}.{table}", privilege]
                )
                if has != (privilege in expected):
                    problems.append(f"{user} {'tiene' if has else 'no tiene'} {privilege} en {schema}.{table}")
    return problems
