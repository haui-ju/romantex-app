from pathlib import Path

import pytest

from app.loader.errors import IncompleteSettings
from app.loader.settings import BACKEND_DIR, DEFAULT_CATALOG_DIR, LoaderSettings

VARIABLES = (
    "DATABASE_URL_CARGA", "DATABASE_URL_SQL_LECTOR", "DB_APP_USER", "OPENAI_API_KEY",
    "EMBEDDING_MODEL", "CDN_BASE_URL", "CATALOGO_DIR",
)  # fmt: skip


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    """Las pruebas no deben depender de las variables reales de quien las ejecuta."""
    for name in VARIABLES:
        monkeypatch.delenv(name, raising=False)


def load(env_file: Path | None = None) -> LoaderSettings:
    return LoaderSettings(_env_file=env_file)  # type: ignore[call-arg]  # pyright no ve este argumento de BaseSettings


def test_reads_the_environment_variables(monkeypatch):
    monkeypatch.setenv("DATABASE_URL_CARGA", "postgresql://carga@h/romantex")
    monkeypatch.setenv("OPENAI_API_KEY", " clave ")
    settings = load()
    assert settings.loader_database_url == "postgresql://carga@h/romantex"
    assert settings.openai_api_key == "clave"


def test_reads_the_env_file_when_the_variable_is_not_set(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("OPENAI_API_KEY=del-archivo\nDATABASE_URL_CARGA=postgresql://carga@h/romantex\n")
    settings = load(env_file)
    assert settings.openai_api_key == "del-archivo"
    assert settings.loader_database_url == "postgresql://carga@h/romantex"


def test_the_real_environment_wins_over_the_env_file(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("OPENAI_API_KEY=del-archivo\n")
    monkeypatch.setenv("OPENAI_API_KEY", "del-entorno")
    assert load(env_file).openai_api_key == "del-entorno"


def test_default_values():
    settings = load()
    assert settings.cdn_base_url == ""
    assert settings.catalog_dir == DEFAULT_CATALOG_DIR
    # No se comprueba el nombre de la carpeta del repositorio: en CI se clona con otro nombre.
    assert settings.catalog_dir.parts[-2:] == ("data", "salida")


def test_empty_catalog_dir_means_default(monkeypatch):
    monkeypatch.setenv("CATALOGO_DIR", "  ")
    assert load().catalog_dir == DEFAULT_CATALOG_DIR


def test_configured_catalog_and_cdn(monkeypatch):
    monkeypatch.setenv("CATALOGO_DIR", "/tmp/salida")
    monkeypatch.setenv("CDN_BASE_URL", "https://cdn.ejemplo.net/")
    settings = load()
    assert settings.catalog_dir == Path("/tmp/salida")
    assert settings.cdn_base_url == "https://cdn.ejemplo.net"


def test_require_names_the_missing_variables(monkeypatch):
    monkeypatch.setenv("DATABASE_URL_CARGA", "x")
    settings = load()
    settings.require("loader_database_url")
    with pytest.raises(IncompleteSettings, match="OPENAI_API_KEY.*DATABASE_URL_SQL_LECTOR"):
        settings.require("loader_database_url", "openai_api_key", "sql_reader_database_url")


def test_by_default_it_reads_backend_env_file():
    # Sin esta configuración el comando ignoraría backend/.env aunque exista.
    assert LoaderSettings.model_config.get("env_file") == BACKEND_DIR / ".env"
    assert BACKEND_DIR.name == "backend" and (BACKEND_DIR / "pyproject.toml").is_file()


def test_the_embedding_model_comes_from_the_environment_and_is_required(monkeypatch):
    with pytest.raises(IncompleteSettings, match="EMBEDDING_MODEL"):
        load().require("embedding_model")
    monkeypatch.setenv("EMBEDDING_MODEL", "text-embedding-3-small")
    assert load().embedding_model == "text-embedding-3-small"
