import os

import pytest
from langsmith import tracing_context

from app.loader.seed.service import seed
from app.loader.settings import LoaderSettings

from .support import database_env, helpers

SERVER = database_env.detect_server()


@pytest.fixture(autouse=True)
def no_langsmith_traces():
    """Las pruebas nunca envían trazas a LangSmith, aunque tu .env las tenga encendidas."""
    with tracing_context(enabled=False):
        yield


def pytest_collection_modifyitems(items):
    if SERVER is not None:
        return
    # En CI una base ausente debe romper la sesión: omitir las pruebas dejaría el flujo en verde sin probar nada.
    if os.environ.get("REQUIRE_DATABASE") == "1":
        raise pytest.UsageError(
            "REQUIRE_DATABASE=1 pero la base de pruebas no responde: no se omiten las pruebas de integración"
        )
    skip_marker = pytest.mark.skip(reason="la base de infra/local no responde: ejecuta ./dev.sh up y ./dev.sh init")
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip_marker)


@pytest.fixture(scope="session")
def server():
    assert SERVER is not None  # las pruebas de integración se omiten si no hay servidor
    database_env.prepare_test_database(SERVER)
    yield SERVER
    database_env.drop_test_database(SERVER)


@pytest.fixture()
def empty_database(server):
    database_env.reset_schemas(server)
    return server


@pytest.fixture()
def database_with_schema(empty_database):
    database_env.run_backend_sql(empty_database)
    return empty_database


@pytest.fixture()
def loader_settings(database_with_schema):
    """Configuración de la carga apuntando a la base de pruebas y al catálogo real."""
    helpers.require_real_catalog()
    return LoaderSettings.model_validate(
        {
            "loader_database_url": database_with_schema.url("carga", database_env.TEST_DATABASE),
            "sql_reader_database_url": database_with_schema.url("sql_lector", database_env.TEST_DATABASE),
            "openai_api_key": "clave",
            "embedding_model": "modelo-de-prueba",
            "DB_APP_USER": database_with_schema.users["app"],
            "catalog_dir": helpers.REAL_CATALOG,
        }
    )


@pytest.fixture()
def catalog_settings(loader_settings):
    """Igual que `loader_settings`, con el catálogo ya cargado."""
    seed(loader_settings)
    return loader_settings
