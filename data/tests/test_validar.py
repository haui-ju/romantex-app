import csv

import pytest
from PIL import Image

from catalogo import definiciones as D
from catalogo import manifiesto, validar
from catalogo import generar as G


@pytest.fixture()
def salida(tmp_path):
    tipos, telas = D.cargar_tipos(), D.cargar_telas()
    tab = G.construir(tipos, telas)
    for v in tab["variantes"]:
        v["imagen_autor"], v["imagen_fuente_url"], v["imagen_licencia"] = "Ana", "https://ej.org/p", "CC BY 4.0 (color modificado)"
    G.escribir_csv(tab, tmp_path / "csv")
    (tmp_path / "imagenes").mkdir()
    Image.new("RGB", (400, 400), "#9B1B30").save(tmp_path / "imagenes" / "t.webp", "WEBP")
    Image.new("RGB", (1200, 800), "#9B1B30").save(tmp_path / "imagenes" / "n.webp", "WEBP")
    for v in tab["variantes"]:
        (tmp_path / "imagenes" / f"{v['sku']}.thumb.webp").write_bytes((tmp_path / "imagenes" / "t.webp").read_bytes())
        (tmp_path / "imagenes" / f"{v['sku']}.webp").write_bytes((tmp_path / "imagenes" / "n.webp").read_bytes())
    (tmp_path / "imagenes" / "t.webp").unlink()
    (tmp_path / "imagenes" / "n.webp").unlink()
    manifiesto.escribir(G.SEMILLA, "2026-11-30", tmp_path)
    return tmp_path


def test_catalogo_completo_sin_incidencias(salida):
    inc, avisos = validar.validar_todo(salida)
    assert inc == [] and avisos == []


def test_imagen_faltante(salida):
    (salida / "imagenes" / "CHN-PRE-RUBI.webp").unlink()
    inc, _ = validar.validar_todo(salida)
    assert any("falta imagenes/CHN-PRE-RUBI.webp" in i for i in inc)


def test_creditos_vacios(salida):
    f = salida / "csv" / "variantes.csv"
    filas = list(csv.DictReader(open(f, encoding="utf-8")))
    filas[0]["imagen_autor"] = ""
    with open(f, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=G.COLUMNAS["variantes"], lineterminator="\n")
        w.writeheader()
        w.writerows(filas)
    inc, _ = validar.validar_todo(salida)
    assert any("imagen_autor" in i for i in inc)


def test_miniatura_con_tamano_incorrecto(salida):
    Image.new("RGB", (300, 300)).save(salida / "imagenes" / "CHN-PRE-RUBI.thumb.webp", "WEBP")
    inc, _ = validar.validar_todo(salida)
    assert any("400x400" in i for i in inc)


def test_imagen_con_exif(salida):
    ex = Image.Exif()
    ex[0x010E] = "descripcion"
    Image.new("RGB", (400, 400)).save(salida / "imagenes" / "CHN-PRE-RUBI.thumb.webp", "WEBP", exif=ex)
    inc, _ = validar.validar_todo(salida)
    assert any("metadatos" in i for i in inc)


def test_fragmento_con_seccion_fuera_de_orden_o_texto_distinto(salida):
    f = salida / "csv" / "fragmentos.csv"
    filas = list(csv.DictReader(open(f, encoding="utf-8")))
    filas[0]["contenido"] = "texto corto"
    with open(f, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=G.COLUMNAS["fragmentos"], lineterminator="\n")
        w.writeheader()
        w.writerows(filas)
    inc, _ = validar.validar_todo(salida)
    assert any("palabras" in i and "CHN-PRE" in i for i in inc) and any("no coincide" in i for i in inc)


def test_documento_faltante(salida):
    f = salida / "csv" / "documentos.csv"
    filas = list(csv.DictReader(open(f, encoding="utf-8")))[1:]
    with open(f, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=G.COLUMNAS["documentos"], lineterminator="\n")
        w.writeheader()
        w.writerows(filas)
    inc, _ = validar.validar_todo(salida)
    assert any("falta su documento" in i for i in inc)


def test_hash_del_manifiesto_desactualizado(salida):
    (salida / "csv" / "colores.csv").write_text("id,nombre,familia,hex,tono\n", encoding="utf-8")
    inc, _ = validar.validar_todo(salida)
    assert any("hash" in i for i in inc) and any("conteo de colores" in i for i in inc)


def test_cli_devuelve_codigo_distinto_de_cero_si_hay_incidencias(salida, monkeypatch):
    from catalogo import __main__ as M
    from catalogo import rutas

    monkeypatch.setattr(rutas, "SALIDA", salida)
    assert M.main(["validar"]) == 0
    (salida / "imagenes" / "CHN-PRE-RUBI.webp").unlink()
    assert M.main(["validar"]) == 1
