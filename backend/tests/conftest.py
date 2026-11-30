import pytest

from . import entorno_bd

SERVIDOR = entorno_bd.detectar_servidor()


def pytest_collection_modifyitems(items):
    if SERVIDOR is not None:
        return
    omitir = pytest.mark.skip(reason="la base de infra/local no responde: ejecuta ./dev.sh up y ./dev.sh init")
    for item in items:
        if "integracion" in item.keywords:
            item.add_marker(omitir)


@pytest.fixture(scope="session")
def servidor():
    entorno_bd.preparar_base_pruebas(SERVIDOR)
    yield SERVIDOR
    entorno_bd.eliminar_base_pruebas(SERVIDOR)


@pytest.fixture()
def base_vacia(servidor):
    entorno_bd.reiniciar_esquemas(servidor)
    return servidor


@pytest.fixture()
def base_con_estructura(base_vacia):
    entorno_bd.ejecutar_sql_backend(base_vacia)
    return base_vacia
