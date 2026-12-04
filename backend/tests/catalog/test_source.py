import pytest

from app.loader.catalog import source
from app.loader.errors import InvalidSource

COLUMNS = {table: ["id", "nombre"] for table in source.TABLES}


@pytest.fixture()
def directory(tmp_path):
    (tmp_path / "csv").mkdir()
    for table in source.TABLES:
        (tmp_path / "csv" / f"{table}.csv").write_text("id,nombre\n1,uno\n", encoding="utf-8")
    # `fragmentos.csv` solo necesita las columnas que se cargan; el resto (id, documento_id) se ignora.
    (tmp_path / "csv" / "fragmentos.csv").write_text("id,tela_id,seccion,contenido\n1,1,usos,x\n", encoding="utf-8")
    return tmp_path


def test_a_complete_source_is_valid(directory):
    source.validate_source(directory, COLUMNS)
    assert source.read_rows(directory, "telas") == [{"id": "1", "nombre": "uno"}]


def test_a_missing_csv_is_named(directory):
    (directory / "csv" / "variantes.csv").unlink()
    with pytest.raises(InvalidSource, match="variantes.csv"):
        source.validate_source(directory, COLUMNS)


def test_a_different_header_is_named(directory):
    (directory / "csv" / "colores.csv").write_text("id,otro\n1,x\n", encoding="utf-8")
    with pytest.raises(InvalidSource, match="colores.csv"):
        source.validate_source(directory, COLUMNS)


def test_fragments_csv_must_have_the_loaded_columns(directory):
    (directory / "csv" / "fragmentos.csv").write_text("id,tela_id,seccion\n1,1,usos\n", encoding="utf-8")
    with pytest.raises(InvalidSource, match="fragmentos.csv.*contenido"):
        source.validate_source(directory, COLUMNS)
