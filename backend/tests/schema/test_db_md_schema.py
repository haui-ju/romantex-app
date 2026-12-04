import re
from pathlib import Path

import pytest

from ..support import database_env
from ..support.helpers import connect

pytestmark = pytest.mark.integration

DB_MD = database_env.BACKEND.parents[2] / "db.md"
EQUIVALENTS = {
    "int": "integer",
    "int[]": "integer[]",
    "timestamptz": "timestamp with time zone",
    "char(7)": "character(7)",
}


def tables_of_db_md(path: Path = DB_MD) -> dict[tuple[str, str], dict[str, dict]]:
    text = path.read_text(encoding="utf-8")
    section = text[text.find("## 4.") : text.find("\n## 5.")]
    tables, current = {}, None
    for line in section.splitlines():
        heading = re.match(r"\*\*`(\w+)\.(\w+)`\*\*", line)
        if heading:
            current = (heading.group(1), heading.group(2))
            tables[current] = {}
        elif current and line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3 and cells[0] not in ("", "Columna") and not set(cells[0]) <= set("-: "):
                type_ = cells[1].replace("`", "")
                tables[current][cells[0]] = {
                    "tipo": EQUIVALENTS.get(type_, type_),
                    "pk": bool(re.search(r"\bPK\b", cells[2])),
                }
        elif line.startswith(("**", "#")) and not line.startswith("**`"):
            current = None
    return tables


def created_tables(conn) -> dict[tuple[str, str], dict[str, dict]]:
    columns = conn.execute(
        """
        SELECT n.nspname, c.relname, a.attname, format_type(a.atttypid, a.atttypmod),
               EXISTS (SELECT 1 FROM pg_index i
                       WHERE i.indrelid = c.oid AND i.indisprimary AND a.attnum = ANY (i.indkey))
        FROM pg_attribute a
        JOIN pg_class c ON c.oid = a.attrelid AND c.relkind = 'r'
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = ANY(%s) AND a.attnum > 0 AND NOT a.attisdropped
        ORDER BY 1, 2, a.attnum
        """,
        [list(database_env.SCHEMAS)],
    ).fetchall()
    tables = {}
    for schema, table, column, type_, pk in columns:
        tables.setdefault((schema, table), {})[column] = {"tipo": type_, "pk": pk}
    return tables


@pytest.mark.skipif(
    not DB_MD.is_file(),
    reason="db.md vive en el repositorio del informe, no en romantex-app: esta prueba solo corre con ambos juntos",
)
def test_tables_match_db_md(database_with_schema):
    with connect(database_with_schema) as conn:
        created = created_tables(conn)
    expected = tables_of_db_md()
    assert set(created) == set(expected)
    for table, columns in expected.items():
        assert created[table] == columns, table


def test_parser_detects_a_different_type(tmp_path):
    md = tmp_path / "db.md"
    md.write_text(
        "## 4. Tablas\n\n**`negocio.telas`**\n\n"
        "| Columna | Tipo | Restricciones |\n|---|---|---|\n| id | bigint | PK |\n\n## 5. x\n"
    )
    assert tables_of_db_md(md)[("negocio", "telas")]["id"] == {"tipo": "bigint", "pk": True}


def test_five_sql_files_run_twice_without_changes(database_with_schema):
    with connect(database_with_schema) as conn:
        before = created_tables(conn)
        conversations = conn.execute("SELECT count(*) FROM chat.conversaciones").fetchone()[0]
    database_env.run_backend_sql(database_with_schema)
    with connect(database_with_schema) as conn:
        assert created_tables(conn) == before
        assert conn.execute("SELECT count(*) FROM chat.conversaciones").fetchone()[0] == conversations == 1
