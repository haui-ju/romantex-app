import psycopg
import pytest

from ..support.helpers import connect, insert_variant, seed_minimal_catalog

pytestmark = pytest.mark.integration


@pytest.fixture()
def catalog(database_with_schema):
    with connect(database_with_schema) as conn:
        seed_minimal_catalog(conn)
        insert_variant(conn, 1, 1, "CHN-PRE-RUBI")
    return database_with_schema


def test_app_reads_the_catalog_and_cannot_modify_it(catalog):
    with connect(catalog, "app") as conn:
        assert conn.execute("SELECT count(*) FROM negocio.v_catalogo").fetchone()[0] == 1
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("DELETE FROM negocio.telas")


def test_app_reads_rag_and_dictionary_but_cannot_write_them(catalog):
    with connect(catalog, "app") as conn:
        conn.execute("SELECT count(*) FROM rag.fragmentos")
        conn.execute("SELECT count(*) FROM diccionario_datos.ejemplos")
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("DELETE FROM rag.fragmentos")


def test_app_reads_and_writes_the_history(catalog):
    with connect(catalog, "app") as conn:
        conn.execute("INSERT INTO chat.mensajes (conversacion_id, rol, partes) VALUES (1, 'usuario', '[]')")
        conn.execute("UPDATE chat.mensajes SET partes = '[{}]'")
        assert conn.execute("SELECT count(*) FROM chat.mensajes").fetchone()[0] == 1
        conn.execute("DELETE FROM chat.mensajes")


def test_sql_reader_reads_the_catalog_and_sees_nothing_else(catalog):
    with connect(catalog, "sql_lector") as conn:
        assert conn.execute("SELECT count(*) FROM negocio.v_catalogo").fetchone()[0] == 1
        for consulta in (
            "SELECT 1 FROM chat.mensajes",
            "SELECT 1 FROM rag.fragmentos",
            "SELECT 1 FROM diccionario_datos.tablas",
        ):
            with pytest.raises(psycopg.errors.InsufficientPrivilege):
                conn.execute(consulta)


def test_table_created_later_in_chat_is_accessible_to_app(catalog):
    with connect(catalog, "carga") as conn:
        conn.execute("CREATE TABLE chat.checkpoints_prueba (id serial PRIMARY KEY, dato text)")
    with connect(catalog, "app") as conn:
        conn.execute("INSERT INTO chat.checkpoints_prueba (dato) VALUES ('x')")
        assert conn.execute("SELECT dato FROM chat.checkpoints_prueba").fetchone() == ("x",)
