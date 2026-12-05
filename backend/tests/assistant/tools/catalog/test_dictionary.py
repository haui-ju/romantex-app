import psycopg
import pytest
from pgvector import Vector
from pgvector.psycopg import register_vector

from app.assistant.tools.catalog.dictionary import MAX_EXAMPLES, fetch_context
from app.assistant.tools.catalog.errors import CatalogUnavailable

from ....support import database_env

pytestmark = pytest.mark.anyio


def vector(position: int) -> list[float]:
    """Vector unitario de 1536 dimensiones: dos iguales son idénticos y dos distintos, ortogonales."""
    return [1.0 if index == position else 0.0 for index in range(1536)]


@pytest.fixture()
def dictionary(server):
    database_env.reset_schemas(server)
    database_env.run_backend_sql(server)
    return server


def fill(server) -> None:
    with psycopg.connect(server.url("carga", database_env.TEST_DATABASE)) as conn:
        register_vector(conn)
        for position, name in enumerate(("v_catalogo", "telas", "usos")):
            table_id = conn.execute(
                "INSERT INTO diccionario_datos.tablas (esquema, nombre, descripcion, embedding)"
                " VALUES ('negocio', %s, 'd', %s) RETURNING id",
                [name, Vector(vector(position))],
            ).fetchone()[0]
            conn.execute(
                "INSERT INTO diccionario_datos.columnas (tabla_id, nombre, tipo, descripcion, embedding)"
                " VALUES (%s, 'c', 'text', 'd', %s)",
                [table_id, Vector(vector(position))],
            )
        for position in range(5):
            conn.execute(
                "INSERT INTO diccionario_datos.ejemplos (pregunta, sql, tablas_usadas, embedding)"
                " VALUES (%s, 'SELECT 1', '{}', %s)",
                [f"pregunta {position}", Vector(vector(position))],
            )


@pytest.mark.integration
async def test_returns_the_closest_tables_with_columns_and_examples(dictionary):
    fill(dictionary)
    context = await fetch_context(dictionary.url("app", database_env.TEST_DATABASE), vector(1))
    assert [table.name for table in context.tables][0] == "negocio.telas" and len(context.tables) == 2
    assert [column.name for column in context.tables[0].columns] == ["c"]
    assert context.examples[0].question == "pregunta 1" and len(context.examples) == MAX_EXAMPLES


@pytest.mark.integration
async def test_an_empty_dictionary_is_reported(dictionary):
    with pytest.raises(CatalogUnavailable, match="está vacío"):
        await fetch_context(dictionary.url("app", database_env.TEST_DATABASE), vector(0))


async def test_an_unreachable_database_never_shows_the_password():
    with pytest.raises(CatalogUnavailable) as raised:
        await fetch_context("postgresql://app:clave-secreta@127.0.0.1:1/romantex", vector(0))
    assert str(raised.value) == "No se pudo leer el diccionario de datos."


@pytest.mark.integration
async def test_pending_rows_keep_the_table_and_hide_the_example(dictionary):
    fill(dictionary)
    with psycopg.connect(dictionary.url("carga", database_env.TEST_DATABASE)) as conn:
        conn.execute("UPDATE diccionario_datos.tablas SET descripcion = 'editada'")
        conn.execute("UPDATE diccionario_datos.ejemplos SET pregunta = 'sin vector' WHERE pregunta = 'pregunta 1'")
    context = await fetch_context(dictionary.url("app", database_env.TEST_DATABASE), vector(1))
    assert len(context.tables) == 2 and context.tables[0].description == "editada"
    assert "sin vector" not in [example.question for example in context.examples]
