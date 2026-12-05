"""El diccionario vive en la base: se siembra una vez y `reembed` lo deja al día después de editarlo."""

import pytest

from app.loader.maintenance.dictionary.view_inspector import table_columns
from app.loader.maintenance.embeddings.service import reembed
from app.loader.seed.service import seed_dictionary

from ...support.fakes import FakeEmbedder
from ...support.helpers import connect, count_rows

pytestmark = pytest.mark.integration

COLUMN = "FROM diccionario_datos.columnas WHERE nombre = %s"


@pytest.fixture()
def dictionary(catalog_settings):
    """Catálogo y diccionario sembrados y con todos sus vectores."""
    seed_dictionary(catalog_settings)
    reembed(catalog_settings, FakeEmbedder())
    return catalog_settings


def one(server, query: str, *params):
    with connect(server) as conn:
        return conn.execute(query, list(params)).fetchone()[0]  # type: ignore[arg-type, index]


def run(server, query: str, *params) -> None:
    with connect(server) as conn:
        conn.execute(query, list(params))  # type: ignore[arg-type]


def comment_of(server, column: str) -> str:
    return one(
        server,
        "SELECT col_description('negocio.v_catalogo'::regclass, attnum) FROM pg_attribute "
        "WHERE attrelid = 'negocio.v_catalogo'::regclass AND attname = %s",
        column,
    )


def test_the_seed_describes_every_column_of_the_view(dictionary, server):
    with connect(server) as conn:
        real = [name for name, _ in table_columns(conn, "negocio.v_catalogo")]
        described = [row[0] for row in conn.execute("SELECT nombre FROM diccionario_datos.columnas ORDER BY id")]
    assert described == real
    assert count_rows(server, "diccionario_datos.ejemplos") == 22


def test_reembed_fills_values_from_the_data_vectors_and_comments(dictionary, server):
    with connect(server) as conn:
        families = [row[0] for row in conn.execute("SELECT DISTINCT familia FROM negocio.colores ORDER BY 1")]
    assert one(server, f"SELECT valores_ejemplo {COLUMN}", "familia") == families
    assert "cortinas" in one(server, f"SELECT valores_ejemplo {COLUMN}", "usos")
    assert one(server, f"SELECT valores_ejemplo {COLUMN}", "sku") is None
    for table in ("tablas", "columnas", "ejemplos"):
        assert one(server, f"SELECT count(*) FROM diccionario_datos.{table} WHERE embedding IS NULL") == 0
    assert comment_of(server, "sku") == one(server, f"SELECT descripcion {COLUMN}", "sku")


def test_nothing_pending_does_not_call_the_service(dictionary):
    fake = FakeEmbedder()
    assert reembed(dictionary, fake) == 0 and fake.calls == 0


def test_an_edit_made_in_the_database_survives_and_only_that_row_is_recomputed(dictionary, server):
    run(server, "UPDATE diccionario_datos.columnas SET sinonimos = ARRAY['no suelta pelo'] WHERE nombre = 'sku'")
    fake = FakeEmbedder()
    assert reembed(dictionary, fake) == 1
    assert one(server, f"SELECT sinonimos {COLUMN}", "sku") == ["no suelta pelo"]


def test_a_new_value_in_the_data_updates_its_column(dictionary, server):
    # Los valores salen de la vista: una familia nueva cuenta cuando ya hay variantes de ese color.
    run(
        server, "UPDATE negocio.colores SET familia = 'morado' WHERE id = (SELECT min(color_id) FROM negocio.variantes)"
    )
    assert reembed(dictionary, FakeEmbedder()) >= 1
    assert "morado" in one(server, f"SELECT valores_ejemplo {COLUMN}", "familia")


def test_an_edited_description_reaches_the_database_comment(dictionary, server):
    run(server, "UPDATE diccionario_datos.columnas SET descripcion = 'Código nuevo.' WHERE nombre = 'sku'")
    reembed(dictionary, FakeEmbedder())
    assert comment_of(server, "sku") == "Código nuevo."


def test_an_example_inserted_by_sql_gets_its_vector(dictionary, server):
    run(
        server,
        "INSERT INTO diccionario_datos.ejemplos (pregunta, sql, tablas_usadas) "
        "VALUES ('¿Hay lonas?', 'SELECT 1', '{negocio.v_catalogo}')",
    )
    assert reembed(dictionary, FakeEmbedder()) == 1
    assert count_rows(server, "diccionario_datos.ejemplos") == 23


def test_force_recomputes_fragments_and_dictionary(dictionary):
    assert reembed(dictionary, FakeEmbedder(), force=True) == 80 + 1 + 27 + 22


def test_a_row_edited_while_computing_stays_pending(dictionary, server):
    run(server, "UPDATE diccionario_datos.ejemplos SET pregunta = 'primera' WHERE id = 1")

    def edits_meanwhile(texts):
        run(server, "UPDATE diccionario_datos.ejemplos SET pregunta = 'segunda' WHERE id = 1")
        return FakeEmbedder()(texts)

    assert reembed(dictionary, edits_meanwhile) == 0
    assert one(server, "SELECT embedding IS NULL FROM diccionario_datos.ejemplos WHERE id = 1")


def test_a_service_error_leaves_the_vector_pending(dictionary, server):
    run(server, "UPDATE diccionario_datos.ejemplos SET pregunta = 'otra' WHERE id = 1")

    def down(texts):
        raise RuntimeError("servicio caído")

    with pytest.raises(RuntimeError):
        reembed(dictionary, down)
    assert one(server, "SELECT embedding IS NULL FROM diccionario_datos.ejemplos WHERE id = 1")
