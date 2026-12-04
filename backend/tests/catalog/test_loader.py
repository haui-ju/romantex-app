import csv
import shutil

import pytest

from app.loader.catalog.service import load_catalog
from app.loader.embeddings.service import reembed
from app.loader.errors import InvalidSource
from app.loader.settings import LoaderSettings

from ..support import database_env
from ..support.fakes import FakeEmbedder
from ..support.helpers import REAL_CATALOG, connect, count_rows

pytestmark = pytest.mark.integration

# Una tela, su relación con fibras y usos y una variante nuevas, para probar que la carga agrega sin tocar el resto.
NEW_ROWS = {
    "telas": {
        "id": "21", "codigo": "NUE-TEL", "nombre": "Tela Nueva", "tipo_tejido_id": "1", "gramaje_gm2": "300",
        "ancho_cm": "140", "martindale_ciclos": "40000", "solidez_luz": "4", "repelente_agua": "false",
        "antimanchas": "false", "apto_mascotas": "true", "apto_exterior": "false", "lavado": "x",
        "descripcion_corta": "x",
    },
    "tela_fibras": {"tela_id": "21", "fibra_id": "1", "porcentaje": "100"},
    "tela_usos": {"tela_id": "21", "uso_id": "1"},
    "variantes": {
        "id": "201", "sku": "NUE-TEL-RUBI", "tela_id": "21", "color_id": "1", "precio_metro": "10.00",
        "stock_metros": "5.0", "activo": "true", "imagen_miniatura_url": "imagenes/a.thumb.webp",
        "imagen_url": "imagenes/a.webp", "imagen_autor": "a", "imagen_fuente_url": "b", "imagen_licencia": "c",
    },
}  # fmt: skip


def test_a_csv_without_structure_in_the_database_is_not_loaded(server, tmp_path):
    database_env.reset_schemas(server)
    settings = LoaderSettings.model_validate(
        {"loader_database_url": server.url("carga", database_env.TEST_DATABASE), "catalog_dir": tmp_path}
    )
    with pytest.raises(InvalidSource):
        load_catalog(settings)


def test_loads_the_catalog_and_the_sheets_without_vectors(loader_settings, server):
    load_catalog(loader_settings)
    assert count_rows(server, "negocio.telas") == 20
    assert count_rows(server, "negocio.variantes") == 200
    assert count_rows(server, "rag.fragmentos") == 80
    with connect(server) as conn:
        assert conn.execute("SELECT count(*) FROM rag.fragmentos WHERE embedding IS NOT NULL").fetchone() == (0,)


def test_two_consecutive_loads_change_nothing_and_do_not_touch_the_chat(loader_settings, server):
    load_catalog(loader_settings)
    reembed(loader_settings, FakeEmbedder())
    with connect(server) as conn:
        conn.execute("INSERT INTO chat.mensajes (conversacion_id, rol, partes) VALUES (1, 'usuario', '[]')")
    load_catalog(loader_settings)
    assert count_rows(server, "negocio.variantes") == 200
    assert count_rows(server, "rag.fragmentos") == 80
    assert count_rows(server, "chat.mensajes") == 1
    # Los textos no cambiaron, así que los vectores ya calculados se conservan.
    with connect(server) as conn:
        assert conn.execute("SELECT count(*) FROM rag.fragmentos WHERE embedding IS NULL").fetchone() == (0,)


@pytest.mark.parametrize(
    ("base", "expected"),
    [
        ("https://cdn.ejemplo.net", "https://cdn.ejemplo.net/imagenes/CHN-PRE-RUBI.webp"),
        ("", "imagenes/CHN-PRE-RUBI.webp"),
    ],
)
def test_image_url_carries_the_cdn_base(loader_settings, server, base, expected):
    load_catalog(loader_settings.model_copy(update={"cdn_base_url": base}))
    with connect(server) as conn:
        url = conn.execute("SELECT imagen_url FROM negocio.variantes WHERE sku = 'CHN-PRE-RUBI'").fetchone()[0]
    assert url == expected


def copy_catalog(target):
    shutil.copytree(REAL_CATALOG / "csv", target / "csv")
    return target


def test_a_new_text_in_the_csv_empties_only_that_fragment_vector(loader_settings, server, tmp_path):
    load_catalog(loader_settings)
    reembed(loader_settings, FakeEmbedder())
    copy = copy_catalog(tmp_path / "salida")
    path = copy / "csv" / "fragmentos.csv"
    with open(path, encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    rows[0]["contenido"] = "Texto nuevo de la ficha."
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    load_catalog(loader_settings.model_copy(update={"catalog_dir": copy}))
    with connect(server) as conn:
        empty = conn.execute("SELECT tela_id, seccion FROM rag.fragmentos WHERE embedding IS NULL").fetchall()
    assert empty == [(int(rows[0]["tela_id"]), rows[0]["seccion"])]


def test_a_fragments_csv_without_the_loaded_columns_is_rejected(loader_settings, server, tmp_path):
    copy = copy_catalog(tmp_path / "salida")
    (copy / "csv" / "fragmentos.csv").write_text("id,otro\n1,x\n", encoding="utf-8")
    with pytest.raises(InvalidSource, match="fragmentos.csv"):
        load_catalog(loader_settings.model_copy(update={"catalog_dir": copy}))
    assert count_rows(server, "negocio.telas") == 0


def test_a_new_fabric_is_added_without_altering_the_others(loader_settings, server, tmp_path):
    load_catalog(loader_settings)
    with connect(server) as conn:
        before = conn.execute("SELECT id, codigo, nombre FROM negocio.telas ORDER BY id").fetchall()
    copy = tmp_path / "salida"
    shutil.copytree(REAL_CATALOG / "csv", copy / "csv")
    for table, row in NEW_ROWS.items():
        with open(copy / "csv" / f"{table}.csv", "a", encoding="utf-8", newline="") as file:
            csv.DictWriter(file, fieldnames=list(row), lineterminator="\n").writerow(row)
    load_catalog(loader_settings.model_copy(update={"catalog_dir": copy}))
    with connect(server) as conn:
        after = conn.execute("SELECT id, codigo, nombre FROM negocio.telas ORDER BY id").fetchall()
    assert after[:20] == before and len(after) == 21 and after[20][1] == "NUE-TEL"
