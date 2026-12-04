import shutil

import pytest
import yaml

from app.loader.errors import InvalidDictionary
from app.loader.maintenance.dictionary import reader
from app.loader.maintenance.dictionary.service import load_dictionary
from app.loader.maintenance.dictionary.view_inspector import table_columns

from ...support.fakes import FakeEmbedder
from ...support.helpers import connect, count_rows

pytestmark = pytest.mark.integration


@pytest.fixture()
def directory(tmp_path):
    shutil.copytree(reader.DICTIONARY_DIR, tmp_path / "dictionary")
    return tmp_path / "dictionary"


def test_every_view_column_is_described_and_none_is_left_over(catalog_settings, server):
    [definition] = reader.read_tables(reader.DICTIONARY_DIR)
    with connect(server) as conn:
        real = {name for name, _ in table_columns(conn, "negocio.v_catalogo")}
    assert set(definition.columns) == real


def test_an_undescribed_column_is_rejected(catalog_settings, directory):
    path = directory / "tables" / "negocio.v_catalogo.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    del data["columns"]["sku"]
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    with pytest.raises(InvalidDictionary, match="sku"):
        load_dictionary(catalog_settings, FakeEmbedder(), directory)


def test_loads_table_columns_and_examples_with_embeddings(catalog_settings, server):
    load_dictionary(catalog_settings, FakeEmbedder())
    assert count_rows(server, "diccionario_datos.tablas") == 1
    assert count_rows(server, "diccionario_datos.columnas") == 27
    assert count_rows(server, "diccionario_datos.ejemplos") == 22
    with connect(server) as conn:
        empty = conn.execute("SELECT count(*) FROM diccionario_datos.columnas WHERE embedding IS NULL").fetchone()[0]
    assert empty == 0


def test_the_family_values_are_the_ones_in_the_database(catalog_settings, server):
    load_dictionary(catalog_settings, FakeEmbedder())
    with connect(server) as conn:
        values = conn.execute(
            "SELECT valores_ejemplo FROM diccionario_datos.columnas WHERE nombre = 'familia'"
        ).fetchone()[0]
        families = [row[0] for row in conn.execute("SELECT DISTINCT familia FROM negocio.colores ORDER BY 1")]
    assert values == families and "rojo" in values


def test_repeating_the_load_does_not_call_the_service_or_duplicate(catalog_settings, server):
    load_dictionary(catalog_settings, FakeEmbedder())
    fake = FakeEmbedder()
    load_dictionary(catalog_settings, fake)
    assert fake.calls == 0
    assert count_rows(server, "diccionario_datos.columnas") == 27
    assert count_rows(server, "diccionario_datos.ejemplos") == 22


def test_removing_an_example_deletes_it_and_keeps_the_rest(catalog_settings, server, directory):
    load_dictionary(catalog_settings, FakeEmbedder())
    path = directory / "examples.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    removed = data["examples"].pop()["question"]
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    fake = FakeEmbedder()
    load_dictionary(catalog_settings, fake, directory)
    assert fake.calls == 0 and count_rows(server, "diccionario_datos.ejemplos") == 21
    with connect(server) as conn:
        assert (
            conn.execute("SELECT count(*) FROM diccionario_datos.ejemplos WHERE pregunta = %s", [removed]).fetchone()[0]
            == 0
        )
