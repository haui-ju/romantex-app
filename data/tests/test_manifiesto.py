import json

from catalogo import definiciones as D
from catalogo import generar as G
from catalogo import manifiesto as M
from catalogo import semilla_sql
from catalogo import tablas as T


def preparar(tmp_path, semilla=G.SEMILLA):
    tab = G.construir(D.cargar_tipos(), D.cargar_telas(), semilla)
    semilla_sql.escribir_sql(tab, tmp_path / "sql")
    return M.escribir(tab, semilla, D.cargar_fecha(), tmp_path), tab


def test_conteos_coinciden_con_las_filas_de_la_semilla(tmp_path):
    m, tab = preparar(tmp_path)
    assert set(m["conteos"]) == set(T.TABLAS)
    for tabla, n in m["conteos"].items():
        assert n == len(tab[tabla])
    assert m["conteos"]["telas"] == 20 and m["conteos"]["variantes"] == 200 and m["conteos"]["fragmentos"] == 80


def test_declara_catalogo_de_demostracion(tmp_path):
    m, _ = preparar(tmp_path)
    assert m["catalogo_de_demostracion"] is True
    assert "no son datos oficiales" in m["nota"]


def test_fecha_viene_de_las_definiciones_y_es_reproducible(tmp_path):
    a, _ = preparar(tmp_path / "a")
    b, _ = preparar(tmp_path / "b")
    assert a["fecha"] == D.cargar_fecha() == "2026-11-30"
    assert (tmp_path / "a" / "manifiesto.json").read_bytes() == (tmp_path / "b" / "manifiesto.json").read_bytes()


def test_claves_ordenadas_y_hash_de_cada_sql(tmp_path):
    m, _ = preparar(tmp_path)
    txt = (tmp_path / "manifiesto.json").read_text(encoding="utf-8")
    assert list(json.loads(txt)) == sorted(json.loads(txt))
    assert set(m["hashes"]) == {f"sql/{archivo}" for archivo in T.ARCHIVOS_SQL}
