import csv
import shutil
from pathlib import Path

import pytest

from app.carga import catalogo, origen
from app.carga.config import Config

from . import entorno_bd
from .test_esquema_negocio import conectar

CATALOGO_REAL = Path(__file__).resolve().parents[2] / "data" / "salida"

pytestmark = pytest.mark.integracion


@pytest.fixture()
def config(base_con_estructura):
    if not (CATALOGO_REAL / "csv").is_dir():
        pytest.skip("falta data/salida/csv: genera el catálogo con la parte data")
    url = base_con_estructura.url("carga", entorno_bd.BASE_PRUEBAS)
    return Config(url_carga=url, catalogo_dir=CATALOGO_REAL)


def contar(servidor, tabla):
    with conectar(servidor) as conn:
        return conn.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0]


def test_un_csv_sin_estructura_en_la_base_no_se_carga(servidor, tmp_path):
    entorno_bd.reiniciar_esquemas(servidor)
    config = Config(url_carga=servidor.url("carga", entorno_bd.BASE_PRUEBAS), catalogo_dir=tmp_path)
    with pytest.raises(origen.OrigenInvalido):
        catalogo.cargar(config)


def test_carga_el_catalogo_y_los_documentos(config, servidor):
    catalogo.cargar(config)
    assert contar(servidor, "negocio.telas") == 20
    assert contar(servidor, "negocio.variantes") == 200
    assert contar(servidor, "rag.documentos") == 20
    assert contar(servidor, "rag.fragmentos") == 0


def test_dos_cargas_seguidas_no_cambian_nada_ni_tocan_el_chat(config, servidor):
    catalogo.cargar(config)
    with conectar(servidor) as conn:
        conn.execute("INSERT INTO chat.mensajes (conversacion_id, rol, partes) VALUES (1, 'usuario', '[]')")
    catalogo.cargar(config)
    assert contar(servidor, "negocio.variantes") == 200
    assert contar(servidor, "rag.documentos") == 20
    assert contar(servidor, "chat.mensajes") == 1


@pytest.mark.parametrize(
    ("base", "esperada"),
    [("https://cdn.ejemplo.net", "https://cdn.ejemplo.net/imagenes/CHN-PRE-RUBI.webp"), ("", "imagenes/CHN-PRE-RUBI.webp")],
)
def test_la_url_de_la_imagen_lleva_la_base_de_la_cdn(config, servidor, base, esperada):
    catalogo.cargar(Config(url_carga=config.url_carga, catalogo_dir=config.catalogo_dir, cdn_base_url=base))
    with conectar(servidor) as conn:
        url = conn.execute("SELECT imagen_url FROM negocio.variantes WHERE sku = 'CHN-PRE-RUBI'").fetchone()[0]
    assert url == esperada


def test_el_hash_de_un_documento_existente_no_se_pisa(config, servidor):
    catalogo.cargar(config)
    with conectar(servidor) as conn:
        conn.execute("UPDATE rag.documentos SET hash = 'vigente' WHERE id = 1")
    catalogo.cargar(config)
    with conectar(servidor) as conn:
        assert conn.execute("SELECT hash FROM rag.documentos WHERE id = 1").fetchone()[0] == "vigente"


def test_una_tela_nueva_se_agrega_sin_alterar_las_demas(config, servidor, tmp_path):
    catalogo.cargar(config)
    with conectar(servidor) as conn:
        antes = conn.execute("SELECT id, codigo, nombre FROM negocio.telas ORDER BY id").fetchall()
    copia = tmp_path / "salida"
    shutil.copytree(CATALOGO_REAL / "csv", copia / "csv")
    agregar = {
        "telas": {"id": "21", "codigo": "NUE-TEL", "nombre": "Tela Nueva", "tipo_tejido_id": "1", "gramaje_gm2": "300",
                  "ancho_cm": "140", "martindale_ciclos": "40000", "solidez_luz": "4", "repelente_agua": "false",
                  "antimanchas": "false", "apto_mascotas": "true", "apto_exterior": "false", "lavado": "x",
                  "descripcion_corta": "x"},
        "tela_fibras": {"tela_id": "21", "fibra_id": "1", "porcentaje": "100"},
        "tela_usos": {"tela_id": "21", "uso_id": "1"},
        "variantes": {"id": "201", "sku": "NUE-TEL-RUBI", "tela_id": "21", "color_id": "1", "precio_metro": "10.00",
                      "stock_metros": "5.0", "activo": "true", "imagen_miniatura_url": "imagenes/a.thumb.webp",
                      "imagen_url": "imagenes/a.webp", "imagen_autor": "a", "imagen_fuente_url": "b", "imagen_licencia": "c"},
    }
    for tabla, fila in agregar.items():
        with open(copia / "csv" / f"{tabla}.csv", "a", encoding="utf-8", newline="") as archivo:
            csv.DictWriter(archivo, fieldnames=list(fila), lineterminator="\n").writerow(fila)
    catalogo.cargar(Config(url_carga=config.url_carga, catalogo_dir=copia))
    with conectar(servidor) as conn:
        despues = conn.execute("SELECT id, codigo, nombre FROM negocio.telas ORDER BY id").fetchall()
    assert despues[:20] == antes and len(despues) == 21 and despues[20][1] == "NUE-TEL"
