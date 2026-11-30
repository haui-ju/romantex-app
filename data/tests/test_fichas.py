import pytest

from catalogo import definiciones as D
from catalogo import fichas as F


@pytest.fixture(scope="module")
def telas():
    return D.cargar_telas()


def test_el_texto_sale_como_cuatro_fragmentos_por_tela_en_orden(telas):
    from catalogo import generar as G

    tab = G.construir(D.cargar_tipos(), telas)
    assert len(tab["documentos"]) == 20 and len(tab["fragmentos"]) == 80
    for d in tab["documentos"]:
        fs = [f for f in tab["fragmentos"] if f["documento_id"] == d["id"]]
        assert [f["seccion"] for f in fs] == list(D.SECCIONES)
        assert d["titulo"].startswith("Ficha técnica – ") and len(d["hash"]) == 64


def test_el_hash_cambia_si_cambia_el_texto(telas):
    import copy

    t = copy.deepcopy(telas[0])
    h = F.hash_ficha(t)
    t["textos"]["cuidado"] += " Una frase más."
    assert F.hash_ficha(t) != h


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
