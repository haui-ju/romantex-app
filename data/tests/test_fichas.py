import pytest

from catalogo import definiciones as D
from catalogo import fichas as F


@pytest.fixture(scope="module")
def telas():
    return D.cargar_telas()


def test_el_texto_sale_como_cuatro_fragmentos_por_tela_en_orden(telas):
    from catalogo import generar as G

    tab = G.construir(D.cargar_tipos(), telas)
    assert len(tab["fragmentos"]) == 80 and "documentos" not in tab
    for tela in tab["telas"]:
        fs = [f for f in tab["fragmentos"] if f["tela_id"] == tela["id"]]
        assert [f["seccion"] for f in fs] == list(D.SECCIONES)
        assert all(set(f) == {"tela_id", "seccion", "contenido"} for f in fs)


def test_ninguna_ficha_menciona_precio_ni_stock(telas):
    for t in telas:
        for s in D.SECCIONES:
            assert not F.PRECIO_O_STOCK.search(F.seccion(t, s)), (t["codigo"], s)


@pytest.mark.parametrize("texto", ["El precio por metro es bajo.", "Cuesta 40 soles.", "Hay stock de sobra.", "S/ 40"])
def test_el_detector_de_precio_y_stock_los_reconoce(texto):
    assert F.PRECIO_O_STOCK.search(texto)


def test_cada_seccion_tiene_entre_60_y_250_palabras(telas):
    for t in telas:
        for s in D.SECCIONES:
            n = F.palabras(F.seccion(t, s))
            assert F.PALABRAS_MIN <= n <= F.PALABRAS_MAX, f"{t['codigo']} {s}: {n} palabras"


def test_sin_marcadores_sin_reemplazar(telas):
    for t in telas:
        for s in D.SECCIONES:
            assert "{" not in F.seccion(t, s), (t["codigo"], s)


def test_coherencia_mascotas_y_martindale(telas):
    for t in telas:
        usos_esp = (F.seccion(t, "usos") + " " + F.seccion(t, "especificaciones")).lower()
        if t["apto_mascotas"]:
            assert "mascota" in usos_esp, t["codigo"]
            assert F.miles(t["martindale"]) in usos_esp, t["codigo"]
        else:
            assert "apta para mascotas" not in usos_esp.replace("no es apta para mascotas", ""), t["codigo"]


def test_coherencia_exterior_y_solidez_a_la_luz(telas):
    for t in telas:
        usos_esp = (F.seccion(t, "usos") + " " + F.seccion(t, "especificaciones")).lower()
        if t["apto_exterior"]:
            assert "exterior" in usos_esp or "terraza" in usos_esp, t["codigo"]
            assert f"solidez a la luz {t['solidez_luz']} " in usos_esp, t["codigo"]


def test_las_fibras_del_texto_son_las_de_la_tela(telas):
    for t in telas:
        esp = F.seccion(t, "especificaciones")
        for nombre, pct in t["fibras"].items():
            assert f"{pct} % {nombre}" in esp, (t["codigo"], nombre)


def test_aviso_de_secciones_casi_iguales(telas):
    import copy

    from catalogo import validar

    a = copy.deepcopy(telas[0])
    b = copy.deepcopy(telas[1])
    b["textos"] = copy.deepcopy(a["textos"])
    avisos = validar.avisos_similitud([a, b])
    assert len(avisos) == 4 and all("CHN-PRE" in x and "CHN-SOF" in x for x in avisos)


def test_las_definiciones_reales_no_disparan_el_aviso(telas):
    from catalogo import validar

    assert validar.avisos_similitud(telas) == []
