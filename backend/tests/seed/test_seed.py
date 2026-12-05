import json
import shutil

import pytest

from app.loader.errors import InvalidSource
from app.loader.seed.service import seed, seed_dictionary
from app.loader.settings import LoaderSettings

from ..support import database_env
from ..support.helpers import REAL_CATALOG, add_fabric, connect, count_rows

pytestmark = pytest.mark.integration


def test_seed_on_an_empty_database_matches_the_manifest(loader_settings, server):
    assert seed(loader_settings) is True
    counts = json.loads((REAL_CATALOG / "manifiesto.json").read_text(encoding="utf-8"))["conteos"]
    for table, expected in counts.items():
        schema = "rag" if table == "fragmentos" else "negocio"
        assert count_rows(server, f"{schema}.{table}") == expected, table
    with connect(server) as conn:
        assert conn.execute("SELECT count(*) FROM rag.fragmentos WHERE embedding IS NOT NULL").fetchone() == (0,)


def test_a_second_run_does_nothing(loader_settings, server):
    assert seed(loader_settings) is True
    assert seed(loader_settings) is False
    assert count_rows(server, "negocio.variantes") == 200


def test_an_edited_price_survives_the_seed_and_shows_in_the_view(loader_settings, server):
    seed(loader_settings)
    with connect(server) as conn:
        conn.execute("UPDATE negocio.variantes SET precio_metro = 999.99 WHERE sku = 'CHN-PRE-RUBI'")
    seed(loader_settings)
    with connect(server) as conn:
        price = conn.execute("SELECT precio_metro FROM negocio.v_catalogo WHERE sku = 'CHN-PRE-RUBI'").fetchone()
    assert price is not None and float(price[0]) == 999.99


def test_a_deleted_row_stays_deleted(loader_settings, server):
    seed(loader_settings)
    with connect(server) as conn:
        conn.execute("DELETE FROM negocio.variantes WHERE sku = 'CHN-PRE-RUBI'")
    seed(loader_settings)
    assert count_rows(server, "negocio.variantes") == 199


def test_a_missing_file_is_named_and_the_database_is_not_touched(loader_settings, server, tmp_path):
    shutil.copytree(REAL_CATALOG / "sql", tmp_path / "sql")
    (tmp_path / "sql" / "02-rag.sql").unlink()
    with pytest.raises(InvalidSource, match="02-rag.sql"):
        seed(loader_settings.model_copy(update={"catalog_dir": tmp_path}))
    assert count_rows(server, "negocio.telas") == 0


def test_a_failing_script_leaves_the_database_empty(loader_settings, server, tmp_path):
    shutil.copytree(REAL_CATALOG / "sql", tmp_path / "sql")
    (tmp_path / "sql" / "02-rag.sql").write_text("INSERT INTO rag.no_existe VALUES (1);", encoding="utf-8")
    with pytest.raises(Exception, match="no_existe"):
        seed(loader_settings.model_copy(update={"catalog_dir": tmp_path}))
    assert count_rows(server, "negocio.telas") == 0


@pytest.mark.parametrize(
    ("base", "expected"),
    [
        ("https://cdn.ejemplo.net", "https://cdn.ejemplo.net/imagenes/CHN-PRE-RUBI.webp"),
        ("", "imagenes/CHN-PRE-RUBI.webp"),
    ],
)
def test_image_url_carries_the_cdn_base(loader_settings, server, base, expected):
    seed(loader_settings.model_copy(update={"cdn_base_url": base}))
    with connect(server) as conn:
        url = conn.execute("SELECT imagen_url FROM negocio.variantes WHERE sku = 'CHN-PRE-RUBI'").fetchone()
    assert url == (expected,)


def test_inserts_without_id_work_after_the_seed(loader_settings, server):
    seed(loader_settings)
    with connect(server) as conn:
        fabric_id = add_fabric(conn)
        variant_id = conn.execute("SELECT id FROM negocio.variantes WHERE sku = 'NUE-TEL-RUBI'").fetchone()
    assert fabric_id == 21 and variant_id == (201,)


def test_without_the_database_url_the_variable_is_named(monkeypatch):
    monkeypatch.setitem(LoaderSettings.model_config, "env_file", None)
    monkeypatch.delenv("DATABASE_URL_CARGA", raising=False)
    from app.loader.errors import IncompleteSettings

    with pytest.raises(IncompleteSettings, match="DATABASE_URL_CARGA"):
        seed(LoaderSettings())


def test_the_seed_needs_the_backend_structure(server, loader_settings):
    database_env.reset_schemas(server)  # esquemas vacíos: sin tablas
    with pytest.raises(Exception, match="telas"):
        seed(loader_settings)


def test_the_dictionary_is_seeded_without_vectors_even_if_the_catalog_has_data(catalog_settings, server):
    assert seed_dictionary(catalog_settings) is True
    with connect(server) as conn:
        counts = conn.execute("SELECT count(*), count(embedding) FROM diccionario_datos.columnas").fetchone()
    assert counts == (27, 0)


def test_a_dictionary_with_rows_is_left_alone(catalog_settings, server):
    seed_dictionary(catalog_settings)
    with connect(server) as conn:
        conn.execute("DELETE FROM diccionario_datos.ejemplos")
    assert seed_dictionary(catalog_settings) is False
    assert count_rows(server, "diccionario_datos.ejemplos") == 0
