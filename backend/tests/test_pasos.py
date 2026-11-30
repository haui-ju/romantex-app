import pytest

from app.carga import __main__ as cli
from app.carga import pasos
from app.carga.config import Config

from . import entorno_bd
from .falsos import VectorizadorFalso
from .test_catalogo import CATALOGO_REAL

pytestmark = pytest.mark.integracion


def test_todo_recorre_los_cinco_pasos_y_termina_bien(base_con_estructura, capsys):
    if not (CATALOGO_REAL / "csv").is_dir():
        pytest.skip("falta data/salida/csv")
    servidor = base_con_estructura
    config = Config(
        url_carga=servidor.url("carga", entorno_bd.BASE_PRUEBAS),
        url_sql_lector=servidor.url("sql_lector", entorno_bd.BASE_PRUEBAS),
        openai_api_key="clave",
        catalogo_dir=CATALOGO_REAL,
    )
    pasos.ejecutar("todo", config, VectorizadorFalso())
    salida = capsys.readouterr().out
    assert [linea.split(":")[0] for linea in salida.splitlines()] == list(pasos.ORDEN)
    assert "verificar: todo correcto" in salida


def test_el_cli_devuelve_error_y_nombra_la_variable_que_falta(monkeypatch, capsys):
    monkeypatch.delenv("DATABASE_URL_CARGA", raising=False)
    assert cli.main(["catalogo"]) == 2
    assert "DATABASE_URL_CARGA" in capsys.readouterr().err
