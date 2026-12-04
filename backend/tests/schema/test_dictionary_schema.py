import psycopg
import pytest

from ..support.helpers import connect

pytestmark = pytest.mark.integration

VECTOR_NULO = "array_fill(0::real, ARRAY[1536])::vector"


def test_dictionary_search_indexes_exist(database_with_schema):
    with connect(database_with_schema) as conn:
        indices = {
            row[0] for row in conn.execute("SELECT indexname FROM pg_indexes WHERE schemaname = 'diccionario_datos'")
        }
    assert {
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
