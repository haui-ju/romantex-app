import io
import json

import numpy as np
import pytest
from PIL import Image

from catalogo import definiciones as D
from catalogo import hoja


def foto_bytes(semilla=1):
    az = np.random.default_rng(semilla)
    a = (120 + 60 * az.random((80, 80, 1)) * np.ones((1, 1, 3))).astype(np.uint8)
    b = io.BytesIO()
    Image.fromarray(a).save(b, "JPEG")
    return b.getvalue()


def candidatas_falsas(telas):
    return {t["codigo"]: [{"fuente": "openverse", "id": f"{t['codigo']}-{i}", "autor": f"Autor <{i}>", "licencia": "CC BY 4.0",
                           "pagina": "https://ej.org/p", "url_imagen": f"https://i/{i}", "url_miniatura": f"https://i/{t['codigo']}/{i}"}
                          for i in range(3)] for t in telas}


def test_la_hoja_muestra_las_candidatas_con_autor_y_licencia(tmp_path):
    telas = D.cargar_telas()
    f = hoja.escribir_hoja(candidatas_falsas(telas), telas, tmp_path / "h.html", bajar=lambda u: foto_bytes())
    txt = f.read_text(encoding="utf-8")
    assert txt.count('class="tarjeta"') == 60 and "CC BY 4.0" in txt and "Autor &lt;1&gt;" in txt
    assert "Descargar elecciones.json" in txt and "data:image/jpeg;base64," in txt


def test_candidata_inaccesible_no_rompe_la_hoja(tmp_path):
    telas = D.cargar_telas()[:2]
    def bajar(u):
        if u.endswith("/0"):
            raise OSError("sin red")
        return foto_bytes()
    f = hoja.escribir_hoja(candidatas_falsas(telas), telas, tmp_path / "h.html", bajar=bajar)
    assert f.read_text(encoding="utf-8").count('class="tarjeta"') == 4


def test_si_falla_la_miniatura_usa_la_imagen_original(tmp_path):
    telas = D.cargar_telas()[:1]
    def bajar(u):
        if "/CHN-PRE/" in u:
            raise OSError("424")
        return foto_bytes()
    por = candidatas_falsas(telas)
    for c in por["CHN-PRE"]:
        c["url_miniatura"] = f"https://i/CHN-PRE/{c['id']}"
    f = hoja.escribir_hoja(por, telas, tmp_path / "h.html", bajar=bajar)
    assert f.read_text(encoding="utf-8").count('class="tarjeta"') == 3


def test_el_json_descargado_tiene_una_entrada_por_tela_elegida(tmp_path):
    from playwright.sync_api import sync_playwright

    telas = D.cargar_telas()[:3]
    f = hoja.escribir_hoja(candidatas_falsas(telas), telas, tmp_path / "h.html", bajar=lambda u: foto_bytes())
    with sync_playwright() as p:
        nav = p.chromium.launch()
        pag = nav.new_page(accept_downloads=True)
        pag.goto(f.as_uri())
        for t in telas[:2]:
            pag.locator(f'.tarjeta[data-codigo="{t["codigo"]}"] .elegir').nth(1).click()
        with pag.expect_download() as d:
            pag.click("#descargar")
        destino = tmp_path / "elecciones.json"
        d.value.save_as(destino)
        nav.close()
    datos = json.loads(destino.read_text(encoding="utf-8"))
    assert set(datos) == {t["codigo"] for t in telas[:2]}
    assert datos[telas[0]["codigo"]] == {"fuente": "openverse", "id": f"{telas[0]['codigo']}-1"}
