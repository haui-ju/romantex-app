import json

from catalogo import definiciones as D
from catalogo import generar as G
from catalogo import manifiesto as M


def preparar(tmp_path, semilla=G.SEMILLA):
    tab = G.construir(D.cargar_tipos(), D.cargar_telas(), semilla)
    G.escribir_csv(tab, tmp_path / "csv")
    return M.escribir(semilla, D.cargar_fecha(), tmp_path)


def test_conteos_coinciden_con_las_filas_de_los_csv(tmp_path):
    m = preparar(tmp_path)
    for tabla, n in m["conteos"].items():
        assert n == len(G.leer_csv(tabla, tmp_path / "csv"))
    assert m["conteos"]["telas"] == 20 and m["conteos"]["variantes"] == 200


def test_declara_catalogo_de_demostracion(tmp_path):
    m = preparar(tmp_path)
    assert m["catalogo_de_demostracion"] is True
    assert "no son datos oficiales" in m["nota"]


def test_fecha_viene_de_las_definiciones_y_es_reproducible(tmp_path):
    a = preparar(tmp_path / "a")
    b = preparar(tmp_path / "b")
    assert a["fecha"] == D.cargar_fecha() == "2026-11-30"
    assert (tmp_path / "a" / "manifiesto.json").read_bytes() == (tmp_path / "b" / "manifiesto.json").read_bytes()


def test_claves_ordenadas_y_hash_de_cada_csv(tmp_path):
    m = preparar(tmp_path)
    txt = (tmp_path / "manifiesto.json").read_text(encoding="utf-8")
    assert list(json.loads(txt)) == sorted(json.loads(txt))
    assert set(m["hashes"]) == {f"csv/{n}.csv" for n in G.ORDEN_CARGA}
