import copy

import pytest

from catalogo import definiciones as D


@pytest.fixture(scope="module")
def reales():
    return D.cargar_tipos(), D.cargar_telas()


def con_cambio(reales, cual, **cambios):
    tipos, telas = reales
    telas = copy.deepcopy(telas)
    t = next(x for x in telas if x["codigo"] == cual)
    t.update(cambios)
    return D.validar(tipos, telas)


def test_definiciones_reales_sin_incidencias(reales):
    tipos, telas = reales
    assert D.validar(tipos, telas) == []
    assert len(telas) == 20


def test_cada_tela_tiene_todos_los_campos(reales):
    _, telas = reales
    for t in telas:
        assert all(c in t for c in D.CAMPOS)


def test_campo_faltante_nombra_tela_y_campo(tmp_path):
    f = tmp_path / "telas.yaml"
    f.write_text("telas:\n  - codigo: AAA-BBB\n    nombre: X\n", encoding="utf-8")
    with pytest.raises(D.ErrorDefinicion, match=r"AAA-BBB.*tipo"):
        D.cargar_telas(f)


def test_codigo_con_formato_invalido(reales):
    assert any("AAA-AAA" in i for i in con_cambio(reales, "CHN-PRE", codigo="chn1"))


def test_codigo_repetido(reales):
    tipos, telas = reales
    telas = copy.deepcopy(telas)
    telas[1]["codigo"] = telas[0]["codigo"]
    assert any("repetido" in i for i in D.validar(tipos, telas))


def test_fibras_que_no_suman_100(reales):
    inc = con_cambio(reales, "CHN-PRE", fibras={"poliéster": 80, "algodón": 15})
    assert any("suman 95" in i for i in inc)


def test_exterior_sin_solidez_suficiente(reales):
    inc = con_cambio(reales, "EXT-ACR", solidez_luz=4)
    assert any("exterior" in i and "solidez" in i for i in inc)


def test_exterior_sin_repelente(reales):
    assert any("repelente" in i for i in con_cambio(reales, "EXT-ACR", repelente_agua=False))


def test_mascotas_con_martindale_bajo(reales):
    assert any("Martindale" in i for i in con_cambio(reales, "CHN-PRE", martindale=20000))


def test_mascotas_con_bucles(reales):
    assert any("bucles" in i for i in con_cambio(reales, "BOU-NUB", apto_mascotas=True, martindale=40000))


def test_gramaje_fuera_de_rango(reales):
    assert any("fuera del rango" in i for i in con_cambio(reales, "VOI-LIV", gramaje=500))


def test_color_repetido_en_la_paleta(reales):
    _, telas = reales
    colores = telas[0]["colores"][:-1] + [telas[0]["colores"][0]]
    assert any("repite" in i for i in con_cambio(reales, "CHN-PRE", colores=colores))


def test_color_inexistente(reales):
    _, telas = reales
    colores = telas[0]["colores"][:-1] + ["Violeta Inventado"]
    assert any("no está en el catálogo de colores" in i for i in con_cambio(reales, "CHN-PRE", colores=colores))


def test_paleta_demasiado_corta(reales):
    _, telas = reales
    assert any("entre 8 y 12" in i for i in con_cambio(reales, "CHN-PRE", colores=telas[0]["colores"][:5]))
