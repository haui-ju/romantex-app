import psycopg
import pytest

from ..support import database_env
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


def insert_dictionary(conn):
    conn.execute(
        "INSERT INTO diccionario_datos.tablas (esquema, nombre, descripcion, embedding) "
        f"VALUES ('negocio', 'v_catalogo', 'd', {VECTOR_NULO})"
    )
    conn.execute(
        "INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, embedding) "
        f"SELECT id, letra, 'text', 'd', {VECTOR_NULO} FROM diccionario_datos.tablas, unnest(ARRAY['a', 'b']) letra"
    )
    conn.execute(
        "INSERT INTO diccionario_datos.ejemplos (pregunta, sql, tablas_usadas, embedding) "
        f"VALUES ('p', 'SELECT 1', '{{}}', {VECTOR_NULO})"
    )


def pending(conn, table: str) -> int:
    return conn.execute(f"SELECT count(*) FROM diccionario_datos.{table} WHERE embedding IS NULL").fetchone()[0]


@pytest.mark.parametrize(
    ("table", "change", "invalidates"),
    [
        ("tablas", "descripcion = 'otra'", True),
        ("columnas", "sinonimos = ARRAY['x'] WHERE nombre = 'a'", True),
        ("columnas", "valores_ejemplo = ARRAY['x'] WHERE nombre = 'a'", True),
        ("columnas", "modo_valores = 'distintos' WHERE nombre = 'a'", False),
        ("columnas", "descripcion = descripcion", False),
        ("columnas", "descripcion = 'otra', embedding = array_fill(1::real, ARRAY[1536])::vector", False),
        ("ejemplos", "pregunta = 'otra'", True),
        ("ejemplos", "sql = 'SELECT 2'", False),
    ],
)
def test_editing_a_vectorized_text_empties_its_vector(database_with_schema, table, change, invalidates):
    with connect(database_with_schema) as conn:
        insert_dictionary(conn)
        conn.execute(f"UPDATE diccionario_datos.{table} SET {change}".encode())
        assert pending(conn, table) == (1 if invalidates else 0)


def test_the_sql_upgrades_an_older_dictionary_without_losing_rows(database_with_schema):
    with connect(database_with_schema) as conn:
        insert_dictionary(conn)
        for table in ("tablas", "columnas", "ejemplos"):
            conn.execute(f"ALTER TABLE diccionario_datos.{table} ALTER COLUMN embedding SET NOT NULL")
        conn.execute("ALTER TABLE diccionario_datos.columnas DROP COLUMN modo_valores")
    database_env.run_backend_sql(database_with_schema)
    with connect(database_with_schema) as conn:
        conn.execute("UPDATE diccionario_datos.columnas SET modo_valores = 'distintos', embedding = NULL")
        assert pending(conn, "columnas") == 2
