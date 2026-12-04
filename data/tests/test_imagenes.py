import io
import json

import numpy as np
import pytest
from PIL import Image

from catalogo import definiciones as D
from catalogo import generar as G
from catalogo import imagenes as I
from catalogo import manifiesto, recolor, semilla_sql


def foto(ancho=1400, alto=None, semilla=5):
    alto = alto or int(ancho * 2 / 3)
    az = np.random.default_rng(semilla)
    y, x = np.mgrid[0:alto, 0:ancho]
    g = np.clip(0.5 + 0.15 * np.sin(x / 3.1) * np.sin(y / 2.7) + 0.05 * az.standard_normal((alto, ancho)), 0.05, 0.95)
    rgb = np.stack([g * 210, g * 190, g * 160], axis=-1).astype(np.uint8)
    b = io.BytesIO()
    Image.fromarray(rgb).save(b, "JPEG", quality=90, exif=Image.Exif())
    return b.getvalue()


@pytest.fixture()
def entorno(tmp_path):
    salida, cache = tmp_path / "salida", tmp_path / "cache"
    tab = G.construir(D.cargar_tipos(), D.cargar_telas())
    semilla_sql.escribir_sql(tab, salida / "sql")
    manifiesto.escribir(tab, G.SEMILLA, "2026-11-30", salida)
    cache.mkdir()
    cand = [{"fuente": "openverse", "id": "ov1", "autor": "Ana Pérez", "licencia": "CC BY 4.0", "pagina": "https://ej.org/p/1",
             "url_imagen": "https://img/1", "url_miniatura": "https://img/1t"}]
    (cache / "chenille.json").write_text(json.dumps(cand), encoding="utf-8")
    return salida, cache


def correr(entorno, elecciones, ancho=1400):
    salida, cache = entorno
    telas = D.cargar_telas()
    return I.ejecutar(salida, elecciones, cache, bajar=lambda u: foto(ancho), telas=telas), salida


def test_tamanos_y_ausencia_de_metadatos(entorno):
    (hechas, pend), salida = correr(entorno, {"CHN-PRE": {"fuente": "openverse", "id": "ov1"}})
    assert hechas == 10
    n = Image.open(salida / "imagenes" / "CHN-PRE-RUBI.webp")
    m = Image.open(salida / "imagenes" / "CHN-PRE-RUBI.thumb.webp")
    assert m.size == (400, 400) and max(n.size) == 1200
    for im in (n, m):
        assert not im.getexif() and not {"exif", "icc_profile", "xmp"} & set(im.info)


def test_no_agranda_si_la_base_es_menor(entorno):
    (hechas, _), salida = correr(entorno, {"CHN-PRE": {"fuente": "openverse", "id": "ov1"}}, ancho=700)
    assert max(Image.open(salida / "imagenes" / "CHN-PRE-RUBI.webp").size) <= 700


def test_color_de_la_variante_cerca_del_hex(entorno):
    _, salida = correr(entorno, {"CHN-PRE": {"fuente": "openverse", "id": "ov1"}})
    rgb = np.asarray(Image.open(salida / "imagenes" / "CHN-PRE-RUBI.webp").convert("RGB"))
    assert recolor.delta_e(recolor.color_medio_lab(rgb), recolor.rgb_a_lab(recolor.hex_a_rgb("#9B1B30"))) <= 12


def test_telas_pendientes_no_generan_imagenes(entorno):
    (hechas, pend), salida = correr(entorno, {"CHN-PRE": {"fuente": "openverse", "id": "ov1"}})
    assert "CHN-SOF" in pend and len(pend) == 19
    assert not list(salida.glob("imagenes/CHN-SOF-*"))


def test_sin_ninguna_eleccion_falla(entorno):
    with pytest.raises(I.SinElecciones):
        correr(entorno, {})


def test_falta_el_archivo_de_elecciones(tmp_path):
    with pytest.raises(I.SinElecciones, match="elecciones.json"):
        I.cargar_elecciones(tmp_path / "elecciones.json")


def test_creditos_en_la_semilla_y_en_el_manifiesto(entorno):
    _, salida = correr(entorno, {"CHN-PRE": {"fuente": "openverse", "id": "ov1"}})
    filas = [ln for ln in (salida / "sql" / "01-negocio.sql").read_text(encoding="utf-8").splitlines()
             if "'CHN-PRE-" in ln]
    assert len(filas) == 10
    assert all("'Ana Pérez', 'https://ej.org/p/1', 'CC BY 4.0 (color modificado)'" in ln for ln in filas)
    otras = [ln for ln in (salida / "sql" / "01-negocio.sql").read_text(encoding="utf-8").splitlines()
             if "'CHN-SOF-" in ln]
    assert otras and all("'Ana Pérez'" not in ln for ln in otras)  # una tela sin foto no hereda crédito
    m = manifiesto.leer(salida)
    assert m["creditos"]["CHN-PRE"]["autor"] == "Ana Pérez"
    assert any(k.startswith("imagenes/CHN-PRE-") for k in m["hashes"])


def test_solo_regenera_las_telas_pedidas(entorno):
    salida, cache = entorno
    el = {"CHN-PRE": {"fuente": "openverse", "id": "ov1"}, "CHN-SOF": {"fuente": "openverse", "id": "ov1"}}
    hechas, _ = I.ejecutar(salida, el, cache, bajar=lambda u: foto(), telas=D.cargar_telas(), solo=["CHN-SOF"])
    assert hechas == 10
    assert list(salida.glob("imagenes/CHN-SOF-*")) and not list(salida.glob("imagenes/CHN-PRE-*"))


def test_solo_conserva_los_creditos_de_las_demas_telas(entorno):
    salida, cache = entorno
    el = {"CHN-PRE": {"fuente": "openverse", "id": "ov1"}, "CHN-SOF": {"fuente": "openverse", "id": "ov1"}}
    I.ejecutar(salida, {"CHN-PRE": el["CHN-PRE"]}, cache, bajar=lambda u: foto(), telas=D.cargar_telas())
    I.ejecutar(salida, el, cache, bajar=lambda u: foto(), telas=D.cargar_telas(), solo=["CHN-SOF"])
    assert set(manifiesto.leer(salida)["creditos"]) == {"CHN-PRE", "CHN-SOF"}
    texto = (salida / "sql" / "01-negocio.sql").read_text(encoding="utf-8")
    assert all("'Ana Pérez'" in ln for ln in texto.splitlines() if "'CHN-PRE-" in ln)
