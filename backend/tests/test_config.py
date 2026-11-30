from pathlib import Path

import pytest

from app.carga.config import CATALOGO_POR_DEFECTO, Config, ConfiguracionIncompleta


def test_lee_las_variables_del_entorno():
    config = Config.desde_entorno({"DATABASE_URL_CARGA": "postgresql://carga@h/romantex", "OPENAI_API_KEY": " clave "})
    assert config.url_carga == "postgresql://carga@h/romantex"
    assert config.openai_api_key == "clave"


def test_valores_por_defecto():
    config = Config.desde_entorno({})
    assert config.cdn_base_url == ""
    assert config.catalogo_dir == CATALOGO_POR_DEFECTO
    assert config.catalogo_dir.parts[-3:] == ("app", "data", "salida")


def test_catalogo_y_cdn_configurados():
    config = Config.desde_entorno({"CATALOGO_DIR": "/tmp/salida", "CDN_BASE_URL": "https://cdn.ejemplo.net/"})
    assert config.catalogo_dir == Path("/tmp/salida")
    assert config.cdn_base_url == "https://cdn.ejemplo.net"


def test_exigir_nombra_las_variables_que_faltan():
    config = Config.desde_entorno({"DATABASE_URL_CARGA": "x"})
    config.exigir("url_carga")
    with pytest.raises(ConfiguracionIncompleta, match="OPENAI_API_KEY.*DATABASE_URL_SQL_LECTOR|DATABASE_URL_SQL_LECTOR.*OPENAI_API_KEY"):
        config.exigir("url_carga", "openai_api_key", "url_sql_lector")
