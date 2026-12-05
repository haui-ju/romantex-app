import pytest

from app.assistant.sql.errors import SqlExecutionError
from app.assistant.sql.executor import execute
from app.assistant.sql.models import ValidatedSql
from app.assistant.sql.validator import validate

from ...support.database_env import TEST_DATABASE

pytestmark = pytest.mark.anyio


async def test_without_a_connection_string_it_names_the_variable():
    with pytest.raises(SqlExecutionError, match="DATABASE_URL_SQL_LECTOR"):
        await execute(validate("SELECT 1"), "")


async def test_an_unreachable_database_never_shows_the_password():
    with pytest.raises(SqlExecutionError) as raised:
        await execute(validate("SELECT 1"), "postgresql://sql_lector:clave-secreta@127.0.0.1:1/romantex")
    assert str(raised.value) == "No se pudo conectar a la base de datos."


def reader_url(server) -> str:
    return server.url("sql_lector", TEST_DATABASE)


@pytest.mark.integration
async def test_returns_columns_and_rows(catalog):
    query = validate("SELECT nombre, ancho_cm FROM negocio.telas ORDER BY nombre")
    result = await execute(query, reader_url(catalog))
    assert result.columns == ["nombre", "ancho_cm"]
    assert result.rows == [["Drill", 150], ["Lino", 150]]


@pytest.mark.integration
@pytest.mark.parametrize(
    "text",
    [
        "SELECT tela, precio_metro, usos FROM negocio.v_catalogo WHERE 'sofá' = ANY(usos) AND tela ILIKE '%lino%'",
        "SELECT to_char(round(avg(ancho_cm), 1), 'FM999.0'), string_agg(nombre, ', ' ORDER BY nombre),"
        " count(*) FILTER (WHERE apto_mascotas) FROM negocio.telas",
        "WITH t AS (SELECT nombre FROM negocio.telas) SELECT lower(nombre) FROM t FETCH FIRST 1 ROWS ONLY",
    ],
)
async def test_the_regenerated_sql_still_runs_in_postgres(catalog, text):
    assert (await execute(validate(text), reader_url(catalog))).columns


@pytest.mark.integration
async def test_an_unknown_column_is_named_without_the_password(catalog):
    with pytest.raises(SqlExecutionError, match="color_favorito") as raised:
        await execute(validate("SELECT color_favorito FROM negocio.telas"), reader_url(catalog))
    assert catalog.passwords["sql_lector"] not in str(raised.value)


@pytest.mark.integration
async def test_a_slow_query_is_cancelled_by_the_role_timeout(catalog):
    # Se salta el validador a propósito: aquí se prueba el segundo candado.
    with pytest.raises(SqlExecutionError, match="tardó demasiado"):
        await execute(ValidatedSql(text="SELECT pg_sleep(5)"), reader_url(catalog))
