from pathlib import Path

import pytest

from app.loader.errors import IncompleteSettings
from app.loader.settings import DEFAULT_CATALOG_DIR, LoaderSettings


def test_reads_the_environment_variables():
    settings = LoaderSettings.from_env(
        {"DATABASE_URL_CARGA": "postgresql://carga@h/romantex", "OPENAI_API_KEY": " clave "}
    )
    assert settings.loader_database_url == "postgresql://carga@h/romantex"
    assert settings.openai_api_key == "clave"


def test_ignores_the_real_environment_when_a_mapping_is_given(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "del-entorno")
    assert LoaderSettings.from_env({}).openai_api_key == ""


def test_default_values():
    settings = LoaderSettings.from_env({})
    assert settings.cdn_base_url == ""
    assert settings.catalog_dir == DEFAULT_CATALOG_DIR
    assert settings.catalog_dir.parts[-3:] == ("app", "data", "salida")


def test_empty_catalog_dir_means_default():
    assert LoaderSettings.from_env({"CATALOGO_DIR": "  "}).catalog_dir == DEFAULT_CATALOG_DIR


def test_configured_catalog_and_cdn():
    settings = LoaderSettings.from_env({"CATALOGO_DIR": "/tmp/salida", "CDN_BASE_URL": "https://cdn.ejemplo.net/"})
    assert settings.catalog_dir == Path("/tmp/salida")
    assert settings.cdn_base_url == "https://cdn.ejemplo.net"


def test_require_names_the_missing_variables():
    settings = LoaderSettings.from_env({"DATABASE_URL_CARGA": "x"})
    settings.require("loader_database_url")
    with pytest.raises(IncompleteSettings, match="OPENAI_API_KEY.*DATABASE_URL_SQL_LECTOR"):
        settings.require("loader_database_url", "openai_api_key", "sql_reader_database_url")
