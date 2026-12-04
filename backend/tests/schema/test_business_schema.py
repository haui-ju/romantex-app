import psycopg
import pytest

from ..support import database_env
from ..support.helpers import connect, insert_variant, seed_minimal_catalog

pytestmark = pytest.mark.integration


def test_tables_and_view_exist(database_with_schema):
    with connect(database_with_schema) as conn:
        tables = {
            row[0]
            for row in conn.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='negocio'")
        }
    assert tables == {
        "tipos_tejido",
        "telas",
        "fibras",
        "tela_fibras",
        "usos",
        "tela_usos",
        "colores",
        "variantes",
        "v_catalogo",
    }


def test_rejects_a_repeated_fabric_color_combination(database_with_schema):
    with connect(database_with_schema) as conn:
        seed_minimal_catalog(conn)
        insert_variant(conn, 1, 1, "CHN-PRE-RUBI")
        with pytest.raises(psycopg.errors.UniqueViolation):
            insert_variant(conn, 2, 1, "OTRO-SKU")


def test_rejects_an_invalid_hex(database_with_schema):
    with connect(database_with_schema) as conn, pytest.raises(psycopg.errors.CheckViolation):
        conn.execute("INSERT INTO negocio.colores VALUES (9, 'Malo', 'rojo', 'rojo', 'medio')")


def test_view_joins_the_flat_data(database_with_schema):
    with connect(database_with_schema) as conn:
        seed_minimal_catalog(conn)
        conn.execute("INSERT INTO negocio.fibras VALUES (1, 'poliéster'), (2, 'algodón')")
        conn.execute("INSERT INTO negocio.tela_fibras VALUES (1, 1, 85), (1, 2, 15)")
        conn.execute("INSERT INTO negocio.usos VALUES (1, 'tapicería')")
        conn.execute("INSERT INTO negocio.tela_usos VALUES (1, 1)")
        insert_variant(conn, 1, 1, "CHN-PRE-RUBI")
        row = conn.execute("SELECT sku, tela, color, familia, fibras, usos FROM negocio.v_catalogo").fetchone()
    assert row == ("CHN-PRE-RUBI", "Chenille Premium", "Rubí", "rojo", "85 % poliéster, 15 % algodón", ["tapicería"])


def test_sql_can_run_twice(database_with_schema):
    database_env.run_backend_sql(database_with_schema)


def test_insert_without_id_takes_the_next_one_and_an_explicit_id_is_kept(database_with_schema):
    with connect(database_with_schema) as conn:
        first = conn.execute("INSERT INTO negocio.usos (nombre) VALUES ('a') RETURNING id").fetchone()
        explicit = conn.execute("INSERT INTO negocio.usos (id, nombre) VALUES (50, 'b') RETURNING id").fetchone()
    assert first == (1,) and explicit == (50,)
