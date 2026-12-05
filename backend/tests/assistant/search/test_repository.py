import pytest
from pgvector import Vector
from pgvector.psycopg import register_vector

from app.assistant.search import SearchFilters, SearchUnavailable
from app.assistant.search.repository import RRF_K, find_fabrics

from ...support import database_env
from ...support.fakes import unit_vector
from ...support.helpers import connect

pytestmark = pytest.mark.anyio

QUERY_VECTOR = unit_vector(0)
FAR = unit_vector(1)
NOTHING = "zzzz"  # ninguna ficha lo contiene


@pytest.fixture()
def fichas(catalog_settings, server):
    """El catálogo real con todas las fichas lejos de la consulta; cada prueba acerca las que quiere."""
    with connect(server) as conn:
        register_vector(conn)
        conn.execute("UPDATE rag.fragmentos SET embedding = %s", [Vector(FAR)])
    return server


def run(server, statement: str, *params) -> list:
    with connect(server) as conn:
        register_vector(conn)
        cursor = conn.execute(statement, list(params))  # type: ignore[arg-type]
        return cursor.fetchall() if cursor.description else []


def bring_close(server, fabric_id: int, section: str = "usos") -> None:
    run(
        server,
        "UPDATE rag.fragmentos SET embedding = %s WHERE tela_id = %s AND seccion = %s",
        Vector(QUERY_VECTOR),
        fabric_id,
        section,
    )


async def search(server, query: str = NOTHING, limit: int = 5, **filters):
    url = server.url("app", database_env.TEST_DATABASE)
    return await find_fabrics(url, QUERY_VECTOR, query, SearchFilters(**filters), limit)


@pytest.mark.integration
async def test_orders_by_meaning_with_the_closest_section_first(fichas):
    bring_close(fichas, 7, "cuidado")
    matches = await search(fichas)
    assert matches[0].fabric_id == 7 and matches[0].meaning_rank == 1 and matches[0].word_rank is None
    assert matches[0].sections[0].name == "cuidado" and len(matches[0].sections) == 4
    assert matches[0].score == pytest.approx(1 / (RRF_K + 1))


@pytest.mark.integration
async def test_returns_each_fabric_once_up_to_the_limit(fichas):
    ids = [match.fabric_id for match in await search(fichas, limit=3)]
    assert len(ids) == len(set(ids)) == 3


@pytest.mark.integration
async def test_words_and_meaning_add_up_and_any_word_is_enough(fichas):
    run(fichas, "UPDATE rag.fragmentos SET contenido = 'Sirve para hamacas.' WHERE tela_id = 9 AND seccion = 'usos'")
    bring_close(fichas, 9)  # editar el texto vació su vector
    matches = await search(fichas, "algo para unas hamacas y unicornios")
    first = matches[0]
    assert first.fabric_id == 9 and (first.meaning_rank, first.word_rank) == (1, 1)
    assert first.score == pytest.approx(2 / (RRF_K + 1)) and first.score > matches[1].score


@pytest.mark.integration
async def test_fragments_without_a_vector_do_not_take_part(fichas):
    run(fichas, "UPDATE rag.fragmentos SET embedding = NULL WHERE tela_id = 1")
    run(fichas, "UPDATE rag.fragmentos SET embedding = NULL WHERE tela_id = 2 AND seccion = 'usos'")
    matches = {match.fabric_id: match for match in await search(fichas, limit=50)}
    assert 1 not in matches and "usos" not in [section.name for section in matches[2].sections]


@pytest.mark.integration
@pytest.mark.parametrize(
    ("filters", "condition"),
    [
        ({"pet_friendly": True}, "t.apto_mascotas"),
        ({"outdoor": True}, "t.apto_exterior"),
        ({"stain_resistant": True}, "t.antimanchas"),
        ({"water_repellent": True}, "t.repelente_agua"),
        (
            {"use": "cortinas"},
            "EXISTS (SELECT 1 FROM negocio.tela_usos tu JOIN negocio.usos u ON u.id = tu.uso_id "
            "WHERE tu.tela_id = t.id AND u.nombre = 'cortinas')",
        ),
        (
            {"color_family": "rojo", "max_price": 50},
            "EXISTS (SELECT 1 FROM negocio.variantes v JOIN negocio.colores c ON c.id = v.color_id "
            "WHERE v.tela_id = t.id AND v.activo AND c.familia = 'rojo' AND v.precio_metro <= 50)",
        ),
    ],
)
async def test_each_filter_keeps_exactly_the_fabrics_that_meet_it(fichas, filters, condition):
    expected = {row[0] for row in run(fichas, f"SELECT t.id FROM negocio.telas t WHERE {condition}")}
    found = {match.fabric_id for match in await search(fichas, limit=50, **filters)}
    assert expected and found == expected


@pytest.mark.integration
async def test_a_fabric_without_variants_on_sale_is_left_out(fichas):
    run(fichas, "UPDATE negocio.variantes SET activo = false WHERE tela_id = 1")
    assert 1 not in [match.fabric_id for match in await search(fichas, limit=50)]


@pytest.mark.integration
async def test_nothing_meets_the_filters(fichas):
    assert await search(fichas, max_price=0.01) == []


async def test_an_unreachable_database_never_shows_the_password():
    with pytest.raises(SearchUnavailable) as raised:
        await find_fabrics("postgresql://app:clave-secreta@127.0.0.1:1/romantex", QUERY_VECTOR, "x", SearchFilters(), 5)
    assert str(raised.value) == "No se pudo buscar en las fichas."
