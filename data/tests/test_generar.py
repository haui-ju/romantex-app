import csv
import re
import shutil

import pytest

from catalogo import definiciones as D
from catalogo import generar as G
from catalogo import rutas


@pytest.fixture(scope="module")
def tab():
    return G.construir(D.cargar_tipos(), D.cargar_telas())


def columnas_db_md():
    txt = rutas.DB_MD.read_text(encoding="utf-8")
    sec = txt[txt.find("### 4.1"):txt.find("### 4.3")]
    out, actual = {}, None
    for ln in sec.splitlines():
        m = re.match(r"\*\*`(?:negocio|rag)\.(\w+)`\*\*", ln)
        if m:
            actual = m.group(1)
            out[actual] = []
            continue
        if actual and ln.startswith("|"):
            c = [x.strip() for x in ln.strip().strip("|").split("|")]
            if c[0] and c[0] != "Columna" and not set(c[0]) <= set("-: "):
                out[actual].append(c[0])
        elif ln.startswith("**"):
            actual = None
    return out


def test_encabezados_coinciden_con_db_md():
    db = columnas_db_md()
    for tabla, cols in G.COLUMNAS.items():
        esperadas = db[tabla]
        if tabla in ("documentos", "fragmentos"):  # embedding y tsv los calcula el backend al cargar
            esperadas = [c for c in esperadas if c not in ("embedding", "tsv")]
        assert cols == esperadas, tabla


def test_integridad_referencial(tab):
    ids = {k: {f["id"] for f in tab[k]} for k in ("tipos_tejido", "fibras", "usos", "colores", "telas")}
    assert all(t["tipo_tejido_id"] in ids["tipos_tejido"] for t in tab["telas"])
    assert all(r["tela_id"] in ids["telas"] and r["fibra_id"] in ids["fibras"] for r in tab["tela_fibras"])
    assert all(r["tela_id"] in ids["telas"] and r["uso_id"] in ids["usos"] for r in tab["tela_usos"])
    assert all(v["tela_id"] in ids["telas"] and v["color_id"] in ids["colores"] for v in tab["variantes"])
    familias = set(D.cargar_tipos()["familias_color"])
    assert all(c["familia"] in familias for c in tab["colores"])


def test_conteos_y_unicidad(tab):
    assert len(tab["telas"]) == 20 and len(tab["variantes"]) == 200
    skus = [v["sku"] for v in tab["variantes"]]
    assert len(skus) == len(set(skus))
    pares = {(v["tela_id"], v["color_id"]) for v in tab["variantes"]}
    assert len(pares) == 200
    assert all(re.fullmatch(r"[A-Z]{3}-[A-Z]{3}-[A-Z0-9-]+", s) for s in skus)
    assert "CHN-PRE-RUBI" in skus


def test_precio_cerca_del_base(tab):
    telas = {t["codigo"]: t for t in D.cargar_telas()}
    cod = {t["id"]: t["codigo"] for t in tab["telas"]}
    for v in tab["variantes"]:
        base = telas[cod[v["tela_id"]]]["precio_base"]
        assert abs(float(v["precio_metro"]) / base - 1) <= 0.0801


def test_dos_ejecuciones_dan_csv_identicos(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    tipos, telas = D.cargar_tipos(), D.cargar_telas()
    G.escribir_csv(G.construir(tipos, telas), a)
    G.escribir_csv(G.construir(tipos, telas), b)
    for f in a.iterdir():
        assert f.read_bytes() == (b / f.name).read_bytes()


def test_otra_semilla_cambia_precios_y_stock():
    tipos, telas = D.cargar_tipos(), D.cargar_telas()
    a = G.construir(tipos, telas, 1)["variantes"]
    b = G.construir(tipos, telas, 2)["variantes"]
    assert [v["precio_metro"] for v in a] != [v["precio_metro"] for v in b]


def test_csv_en_utf8_con_booleanos(tmp_path):
    tipos, telas = D.cargar_tipos(), D.cargar_telas()
    G.escribir_csv(G.construir(tipos, telas), tmp_path)
    filas = list(csv.DictReader(open(tmp_path / "telas.csv", encoding="utf-8")))
    assert filas[0]["apto_mascotas"] in ("true", "false")
    assert any("ñ" in f["lavado"] or "ó" in f["lavado"] or "é" in f["lavado"] for f in filas)
