import pytest

from app.carga import origen

COLUMNAS = {tabla: ["id", "nombre"] for tabla in origen.TABLAS}


@pytest.fixture()
def directorio(tmp_path):
    (tmp_path / "csv").mkdir()
    for tabla in origen.TABLAS:
        (tmp_path / "csv" / f"{tabla}.csv").write_text("id,nombre\n1,uno\n", encoding="utf-8")
    return tmp_path


def test_un_origen_completo_es_valido(directorio):
    origen.validar_origen(directorio, COLUMNAS)
    assert origen.leer_filas(directorio, "telas") == [{"id": "1", "nombre": "uno"}]


def test_un_csv_ausente_se_nombra(directorio):
    (directorio / "csv" / "variantes.csv").unlink()
    with pytest.raises(origen.OrigenInvalido, match="variantes.csv"):
        origen.validar_origen(directorio, COLUMNAS)


def test_un_encabezado_distinto_se_nombra(directorio):
    (directorio / "csv" / "colores.csv").write_text("id,otro\n1,x\n", encoding="utf-8")
    with pytest.raises(origen.OrigenInvalido, match="colores.csv"):
        origen.validar_origen(directorio, COLUMNAS)
