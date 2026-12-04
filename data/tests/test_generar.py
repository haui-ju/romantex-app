import re

import pytest

from catalogo import definiciones as D
from catalogo import generar as G
from catalogo import rutas, semilla_sql
from catalogo import tablas as T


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


# Columnas que la base genera o calcula y que, por eso, la semilla no trae.
GENERADAS = {"fragmentos": {"id", "embedding", "tsv"}}


def test_columnas_coinciden_con_db_md():
    db = columnas_db_md()
    for tabla, cols in T.COLUMNAS.items():
        esperadas = [c for c in db[tabla] if c not in GENERADAS.get(tabla, ())]
        assert cols == esperadas, tabla


def test_integridad_referencial(tab):
    ids = {k: {f["id"] for f in tab[k]} for k in ("tipos_tejido", "fibras", "usos", "colores", "telas")}
    assert all(t["tipo_tejido_id"] in ids["tipos_tejido"] for t in tab["telas"])
    assert all(r["tela_id"] in ids["telas"] and r["fibra_id"] in ids["fibras"] for r in tab["tela_fibras"])
    assert all(r["tela_id"] in ids["telas"] and r["uso_id"] in ids["usos"] for r in tab["tela_usos"])
    assert all(v["tela_id"] in ids["telas"] and v["color_id"] in ids["colores"] for v in tab["variantes"])
    familias = set(D.cargar_tipos()["familias_color"])
    assert all(c["familia"] in familias for c in tab["colores"])
    assert all(f["tela_id"] in ids["telas"] for f in tab["fragmentos"])


def test_conteos_y_unicidad(tab):
    assert len(tab["telas"]) == 20 and len(tab["variantes"]) == 200 and len(tab["fragmentos"]) == 80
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


def test_dos_ejecuciones_dan_sql_identicos(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    tipos, telas = D.cargar_tipos(), D.cargar_telas()
    semilla_sql.escribir_sql(G.construir(tipos, telas), a)
    semilla_sql.escribir_sql(G.construir(tipos, telas), b)
    assert sorted(f.name for f in a.iterdir()) == ["01-negocio.sql", "02-rag.sql"]
    for f in a.iterdir():
        assert f.read_bytes() == (b / f.name).read_bytes()


def test_otra_semilla_cambia_precios_y_stock():
    tipos, telas = D.cargar_tipos(), D.cargar_telas()
    a = G.construir(tipos, telas, 1)["variantes"]
    b = G.construir(tipos, telas, 2)["variantes"]
    assert [v["precio_metro"] for v in a] != [v["precio_metro"] for v in b]


@pytest.fixture(scope="module")
def sql(tab):
    return semilla_sql.texto_sql(tab)


def test_cada_archivo_empieza_con_el_usuario_que_lo_ejecuta(sql):
    assert all(texto.startswith("-- usuario: carga\n") for texto in sql.values())


def test_la_semilla_solo_inserta_y_nunca_pisa(sql):
    for archivo, texto in sql.items():
        inserts = texto.count("INSERT INTO ")
        assert inserts == len([t for t in T.ARCHIVOS_SQL[archivo]]) == texto.count("ON CONFLICT DO NOTHING;")
        assert not re.search(r"^\s*(UPDATE|DELETE|TRUNCATE|DROP|ALTER)\b", texto, re.IGNORECASE | re.MULTILINE), archivo


def test_una_fila_por_linea_y_tantas_como_en_las_tablas(sql, tab):
    for archivo, nombres in T.ARCHIVOS_SQL.items():
        filas = len(re.findall(r"^  \(", sql[archivo], re.MULTILINE))
        assert filas == sum(len(tab[n]) for n in nombres), archivo


def test_negocio_en_orden_de_llaves_foraneas_y_rag_aparte(sql):
    orden = re.findall(r"INSERT INTO negocio\.(\w+)", sql["01-negocio.sql"])
    assert orden == ["tipos_tejido", "fibras", "usos", "colores", "telas", "tela_fibras", "tela_usos", "variantes"]
    assert re.findall(r"INSERT INTO (\S+)", sql["02-rag.sql"]) == ["rag.fragmentos"]
    assert "negocio." not in sql["02-rag.sql"]


def test_fragmentos_sin_columnas_generadas(sql):
    encabezado = re.search(r"INSERT INTO rag\.fragmentos \(([^)]*)\)", sql["02-rag.sql"]).group(1)
    assert encabezado == "tela_id, seccion, contenido"


@pytest.mark.parametrize(
    ("valor", "columna", "esperado"),
    [
        ("D'Or", "nombre", "'D''Or'"),
        ("Rojo", "nombre", "'Rojo'"),
        (True, "activo", "true"),
        (False, "activo", "false"),
        (340, "gramaje_gm2", "340"),
        (None, "martindale_ciclos", "NULL"),
        ("12.30", "precio_metro", "12.30"),
        ("250.0", "stock_metros", "250.0"),
    ],
)
def test_literales_por_tipo(valor, columna, esperado):
    assert semilla_sql.literal(valor, columna) == esperado


def test_un_numerico_que_no_es_numero_se_rechaza():
    with pytest.raises(ValueError, match="precio_metro"):
        semilla_sql.literal("1; DROP TABLE x", "precio_metro")


def test_aplicar_creditos_solo_a_las_telas_con_credito():
    tab = G.construir(D.cargar_tipos(), D.cargar_telas())
    G.aplicar_creditos(tab, {"CHN-PRE": {"autor": "Ana", "fuente_url": "https://ej.org/p", "licencia": "CC BY 4.0 (color modificado)"}})
    con = [v for v in tab["variantes"] if v["imagen_autor"]]
    assert con and all(v["sku"].startswith("CHN-PRE-") for v in con)
    assert {v["imagen_licencia"] for v in con} == {"CC BY 4.0 (color modificado)"}


def test_regenerar_conserva_los_creditos_del_manifiesto(tmp_path, monkeypatch):
    from catalogo import manifiesto

    monkeypatch.setattr(rutas, "SALIDA", tmp_path)
    tab0 = G.construir(D.cargar_tipos(), D.cargar_telas())
    credito = {"autor": "Ana", "fuente_url": "https://ej.org/p", "licencia": "CC BY 4.0 (color modificado)"}
    G.aplicar_creditos(tab0, {"CHN-PRE": credito})
    manifiesto.escribir(tab0, G.SEMILLA, "2026-11-30", tmp_path)
    tab, _ = G.generar()
    propias = [v for v in tab["variantes"] if v["imagen_autor"]]
    assert propias and all(v["imagen_autor"] == "Ana" for v in propias)
    assert "'Ana'" in (tmp_path / "sql" / "01-negocio.sql").read_text(encoding="utf-8")
