"""El catálogo por HTTP: contra la base real y con la base caída."""

import logging

import pytest
from fastapi.testclient import TestClient

from app.common.settings import ServerSettings
from app.main import create_app

from ...support import database_env, helpers


def client(url: str = "") -> TestClient:
    settings = ServerSettings(_env_file=None, FAKE_LLM=True, DATABASE_URL_APP=url)  # type: ignore[call-arg]
    return TestClient(create_app(settings))


@pytest.fixture()
def catalog(database_with_schema):
    """Una tela con dos colores a la venta, uno inactivo, y otra tela sin nada a la venta."""
    with helpers.connect(database_with_schema) as conn:
        helpers.seed_minimal_catalog(conn)
        conn.execute("INSERT INTO negocio.colores VALUES (3, 'Gris', 'gris', '#888888', NULL)")
        helpers.insert_variant(conn, 1, 1, "CHN-PRE-RUBI")
        helpers.insert_variant(conn, 2, 2, "CHN-PRE-ARENA")
        helpers.insert_variant(conn, 3, 3, "CHN-PRE-GRIS")
        conn.execute("UPDATE negocio.variantes SET activo = false WHERE id = 3")
        conn.execute("UPDATE negocio.variantes SET stock_metros = 0 WHERE id = 2")
        conn.execute(
            "INSERT INTO negocio.telas (id, codigo, nombre, tipo_tejido_id, gramaje_gm2, ancho_cm, descripcion_corta) "
            "VALUES (2, 'SIN-VEN', 'Sin venta', 1, 100, 100, 'x')"
        )
        for section in ("cuidado", "descripcion"):
            conn.execute(
                "INSERT INTO rag.fragmentos (tela_id, seccion, contenido) VALUES (1, %s, %s)", [section, section]
            )
    return client(database_with_schema.url("app", database_env.TEST_DATABASE))


@pytest.mark.integration
def test_the_list_has_only_what_is_for_sale(catalog):
    (fabric,) = catalog.get("/products").json()["telas"]
    assert (fabric["codigo"], fabric["nombre"], fabric["tipo_tejido"]) == ("CHN-PRE", "Chenille Premium", "chenille")
    assert fabric["usos"] == [] and "fibras" not in fabric
    assert sorted(v["sku"] for v in fabric["variantes"]) == ["CHN-PRE-ARENA", "CHN-PRE-RUBI"]
    ruby = next(v for v in fabric["variantes"] if v["sku"] == "CHN-PRE-RUBI")
    assert ruby == {
        "sku": "CHN-PRE-RUBI",
        "color": "Rubí",
        "familia": "rojo",
        "hex": "#9B1B30",
        "tono": "oscuro",
        "precio_metro": 10.0,
        "moneda": "PEN",
        "stock_metros": 5.0,
        "imagen_miniatura_url": "a",
        "imagen_url": "b",
    }


@pytest.mark.integration
def test_the_detail_brings_the_credit_the_other_colors_and_the_sheet_in_order(catalog):
    detail = catalog.get("/products/CHN-PRE-RUBI").json()
    assert detail["variante"]["credito"] == {"autor": "c", "fuente_url": "d", "licencia": "e"}
    assert [color["sku"] for color in detail["otros_colores"]] == ["CHN-PRE-ARENA"]
    assert [section["seccion"] for section in detail["ficha"]] == ["descripcion", "cuidado"]
    fabric = detail["tela"]
    assert fabric["martindale_ciclos"] is None and fabric["solidez_luz"] is None and fabric["lavado"] is None
    assert fabric["fibras"] is None and "variantes" not in fabric


@pytest.mark.integration
@pytest.mark.parametrize("sku", ["NO-EXISTE", "CHN-PRE-GRIS"])
def test_an_unknown_or_inactive_sku_is_not_found(catalog, sku):
    response = catalog.get(f"/products/{sku}")
    assert response.status_code == 404 and "no está a la venta" in response.json()["detail"]


@pytest.mark.parametrize("url", ["", "postgresql://usuario:clave-secreta@127.0.0.1:1/base"])
@pytest.mark.parametrize("path", ["/products", "/products/CHN-PRE-RUBI"])
def test_without_a_database_both_answer_503_without_connection_data(url, path, caplog):
    with caplog.at_level(logging.WARNING, logger="app"):
        response = client(url).get(path)
    assert response.status_code == 503 and response.json() == {"detail": "El catálogo no está disponible por ahora."}
    assert "clave-secreta" not in response.text + caplog.text


def test_both_endpoints_are_documented():
    paths = client().get("/openapi.json").json()["paths"]
    assert {"/products", "/products/{sku}"} <= set(paths)
