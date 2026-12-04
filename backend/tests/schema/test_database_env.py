import psycopg
import pytest

from ..support import database_env

pytestmark = pytest.mark.integration


def test_test_database_has_the_four_loader_schemas(empty_database):
    with psycopg.connect(empty_database.url("carga", database_env.TEST_DATABASE)) as conn:
        rows = conn.execute(
            "SELECT nspname, pg_get_userbyid(nspowner) FROM pg_namespace WHERE nspname = ANY(%s) ORDER BY 1",
            [list(database_env.SCHEMAS)],
        ).fetchall()
    assert rows == [(e, empty_database.users["carga"]) for e in sorted(database_env.SCHEMAS)]


def test_user_of_file_is_read_from_the_first_line(tmp_path):
    with_user = tmp_path / "02.sql"
    with_user.write_text("-- usuario: app\nSELECT 1;\n")
    without_user = tmp_path / "01.sql"
    without_user.write_text("SELECT 1;\n")
    assert database_env.user_of_file(with_user) == "app"
    assert database_env.user_of_file(without_user) == "carga"
