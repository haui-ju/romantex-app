import psycopg
import pytest

from ..support.helpers import connect, seed_minimal_catalog

pytestmark = pytest.mark.integration

VECTOR_NULO = "array_fill(0::real, ARRAY[1536])::vector"


def insert_document(conn, id_, fabric_id=1):
    conn.execute("INSERT INTO rag.documentos VALUES (%s, %s, 'Ficha técnica – X', 'hash')", [id_, fabric_id])


def test_each_fabric_has_a_single_document(database_with_schema):
    with connect(database_with_schema) as conn:
        seed_minimal_catalog(conn)
        insert_document(conn, 1)
        with pytest.raises(psycopg.errors.UniqueViolation):
            insert_document(conn, 2)


def test_indexed_text_is_computed_automatically(database_with_schema):
    with connect(database_with_schema) as conn:
        seed_minimal_catalog(conn)
        insert_document(conn, 1)
        conn.execute(
            f"INSERT INTO rag.fragmentos (id, documento_id, tela_id, seccion, contenido, embedding) "
            f"VALUES (1, 1, 1, 'usos', 'sofás resistentes a mascotas', {VECTOR_NULO})"
        )
        coincidencias = conn.execute(
            "SELECT count(*) FROM rag.fragmentos WHERE tsv @@ plainto_tsquery('spanish', 'mascota')"
        ).fetchone()[0]
    assert coincidencias == 1


def test_fragment_requires_embedding_and_valid_section(database_with_schema):
    with connect(database_with_schema) as conn:
        seed_minimal_catalog(conn)
        insert_document(conn, 1)
        with pytest.raises(psycopg.errors.NotNullViolation):
            conn.execute(
                "INSERT INTO rag.fragmentos (id, documento_id, tela_id, seccion, contenido) "
                "VALUES (1, 1, 1, 'usos', 'x')"
            )
        with pytest.raises(psycopg.errors.CheckViolation):
            conn.execute(
                f"INSERT INTO rag.fragmentos (id, documento_id, tela_id, seccion, contenido, embedding) "
                f"VALUES (1, 1, 1, 'otra', 'x', {VECTOR_NULO})"
            )


def test_search_indexes_exist(database_with_schema):
    with connect(database_with_schema) as conn:
        indices = {
            row[0]
            for row in conn.execute("SELECT indexname FROM pg_indexes WHERE schemaname IN ('rag', 'diccionario_datos')")
        }
    assert {
        "fragmentos_embedding_idx",
        "fragmentos_tsv_idx",
        "fragmentos_tela_id_idx",
        "tablas_embedding_idx",
        "columnas_embedding_idx",
        "ejemplos_embedding_idx",
    } <= indices


def test_the_dictionary_does_not_repeat_tables(database_with_schema):
    insertar = (
        "INSERT INTO diccionario_datos.tablas (esquema, nombre, descripcion, embedding) "
        f"VALUES ('negocio', 'v_catalogo', %s, {VECTOR_NULO})"
    )
    with connect(database_with_schema) as conn:
        conn.execute(insertar, ["x"])
        with pytest.raises(psycopg.errors.UniqueViolation):
            conn.execute(insertar, ["y"])
