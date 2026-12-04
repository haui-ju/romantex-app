import pytest
from PIL import Image

from catalogo import definiciones as D
from catalogo import generar as G
from catalogo import manifiesto, semilla_sql, validar

CREDITO = {"autor": "Ana", "fuente_url": "https://ej.org/p", "licencia": "CC BY 4.0 (color modificado)"}


def armar(destino, sin_credito=()):
    """Escribe una salida completa: semilla SQL, imágenes y manifiesto."""
    tab = G.construir(D.cargar_tipos(), D.cargar_telas())
    G.aplicar_creditos(tab, {t["codigo"]: CREDITO for t in tab["telas"] if t["codigo"] not in sin_credito})
    semilla_sql.escribir_sql(tab, destino / "sql")
    (destino / "imagenes").mkdir()
    for v in tab["variantes"]:
        Image.new("RGB", (400, 400), "#9B1B30").save(destino / "imagenes" / f"{v['sku']}.thumb.webp", "WEBP")
        Image.new("RGB", (1200, 800), "#9B1B30").save(destino / "imagenes" / f"{v['sku']}.webp", "WEBP")
    manifiesto.escribir(tab, G.SEMILLA, "2026-11-30", destino)
    return tab


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    d = tmp_path_factory.mktemp("salida")
    armar(d)
    return d


@pytest.fixture()
def salida(base, tmp_path):
    """Copia de la salida completa para que cada prueba la estropee a su manera."""
    import shutil

    destino = tmp_path / "salida"
    shutil.copytree(base, destino)
    return destino


def test_catalogo_completo_sin_incidencias(salida):
    inc, avisos = validar.validar_todo(salida)
    assert inc == [] and avisos == []


def test_sql_editado_a_mano(salida):
    f = salida / "sql" / "01-negocio.sql"
    f.write_text(f.read_text(encoding="utf-8").replace("INSERT", "insert", 1), encoding="utf-8")
    inc, _ = validar.validar_todo(salida)
    assert any("sql/01-negocio.sql" in i and "no coincide" in i for i in inc)
    assert any("hash de sql/01-negocio.sql" in i for i in inc)


def test_sql_faltante(salida):
    (salida / "sql" / "02-rag.sql").unlink()
    inc, _ = validar.validar_todo(salida)
    assert "falta sql/02-rag.sql" in inc


def test_definiciones_cambiadas_sin_regenerar(salida, monkeypatch):
    telas = D.cargar_telas()
    telas[0]["precio_base"] += 1
    monkeypatch.setattr(D, "cargar_telas", lambda: telas)
    inc, _ = validar.validar_todo(salida)
    assert any("no coincide con las definiciones" in i for i in inc)


def test_ficha_que_menciona_precio(salida, monkeypatch):
    tab = validar.tablas_esperadas(salida)
    tab["fragmentos"][0]["contenido"] += " Cuesta 12 soles el metro."
    assert any("precio o stock" in i for i in validar.validar_fichas(tab, D.cargar_telas()))


def test_ficha_corta_o_con_secciones_desordenadas(salida):
    tab = validar.tablas_esperadas(salida)
    tab["fragmentos"][0]["contenido"] = "texto corto"
    assert any("palabras" in i for i in validar.validar_fichas(tab, D.cargar_telas()))
    tab = validar.tablas_esperadas(salida)
    tab["fragmentos"][0], tab["fragmentos"][1] = tab["fragmentos"][1], tab["fragmentos"][0]
    assert any("en ese orden" in i for i in validar.validar_fichas(tab, D.cargar_telas()))


def test_imagen_faltante(salida):
    (salida / "imagenes" / "CHN-PRE-RUBI.webp").unlink()
    inc, _ = validar.validar_todo(salida)
    assert any("falta imagenes/CHN-PRE-RUBI.webp" in i for i in inc)


def test_creditos_vacios(tmp_path):
    armar(tmp_path, sin_credito=("CHN-PRE",))
    inc, _ = validar.validar_todo(tmp_path)
    assert any("imagen_autor" in i and "CHN-PRE" in i for i in inc)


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


def test_hash_del_manifiesto_desactualizado(salida):
    Image.new("RGB", (1000, 700), "#000000").save(salida / "imagenes" / "CHN-PRE-RUBI.webp", "WEBP")
    inc, _ = validar.validar_todo(salida)
    assert any("hash de imagenes/CHN-PRE-RUBI.webp" in i for i in inc)


def test_cli_devuelve_codigo_distinto_de_cero_si_hay_incidencias(salida, monkeypatch):
    from catalogo import __main__ as M
    from catalogo import rutas

    monkeypatch.setattr(rutas, "SALIDA", salida)
    assert M.main(["validar"]) == 0
    (salida / "imagenes" / "CHN-PRE-RUBI.webp").unlink()
    assert M.main(["validar"]) == 1
