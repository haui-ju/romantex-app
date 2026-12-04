import shutil

import pytest
import yaml

from app.loader.errors import InvalidDictionary
from app.loader.maintenance.dictionary import reader
from app.loader.maintenance.dictionary.models import ColumnEntry, ValuesMode


@pytest.fixture()
def directory(tmp_path):
    shutil.copytree(reader.DICTIONARY_DIR, tmp_path / "dictionary")
    return tmp_path / "dictionary"


def edit_view(directory, change):
    path = directory / "tables" / "negocio.v_catalogo.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")


def test_the_real_dictionary_is_valid():
    [table] = reader.read_tables(reader.DICTIONARY_DIR)
    assert table.qualified_name == "negocio.v_catalogo"
    assert table.columns["familia"].values is ValuesMode.DISTINCT
    assert table.columns["usos"].values is ValuesMode.DISTINCT_FROM_LIST
    assert len(reader.read_examples(reader.DICTIONARY_DIR)) == 22


def test_an_unknown_key_is_rejected_naming_the_file(directory):
    edit_view(directory, lambda data: data["columns"]["sku"].update(sinonimos=["x"]))
    with pytest.raises(InvalidDictionary, match=r"negocio\.v_catalogo\.yaml.*sinonimos"):
        reader.read_tables(directory)


def test_a_column_without_description_is_rejected(directory):
    edit_view(directory, lambda data: data["columns"]["sku"].pop("description"))
    with pytest.raises(InvalidDictionary, match=r"negocio\.v_catalogo\.yaml.*description"):
        reader.read_tables(directory)


def test_the_file_name_must_match_schema_and_table(directory):
    (directory / "tables" / "negocio.v_catalogo.yaml").rename(directory / "tables" / "otra.yaml")
    with pytest.raises(InvalidDictionary, match=r"otra\.yaml.*negocio\.v_catalogo\.yaml"):
        reader.read_tables(directory)


def test_an_example_without_sql_is_rejected(directory):
    path = directory / "examples.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    del data["examples"][0]["sql"]
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    with pytest.raises(InvalidDictionary, match=r"examples\.yaml"):
        reader.read_examples(directory)


def test_the_column_text_includes_synonyms_and_values():
    column = ColumnEntry(
        table="negocio.v_catalogo",
        name="familia",
        type="text",
        description="Color general.",
        example_values=["azul", "rojo"],
        synonyms=["color", "gama"],
    )
    assert column.embedding_text() == (
        "negocio.v_catalogo.familia (text): Color general. También se dice: color, gama. Valores: azul, rojo."
    )
