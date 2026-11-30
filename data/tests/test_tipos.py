import re

import yaml

from catalogo import rutas


def cargar():
    return yaml.safe_load((rutas.DEFINICIONES / "tipos.yaml").read_text(encoding="utf-8"))


def familias_db():
    txt = rutas.DB_MD.read_text(encoding="utf-8")
    m = re.search(r"\| familia \| text +\| NOT NULL +\| Color general para buscar: ([^|]+?) *\|", txt)
    assert m, "db.md no describe las familias de color"
    return {f.strip() for f in m.group(1).split(",")}


def test_familias_coinciden_con_db_md():
    assert set(cargar()["familias_color"]) == familias_db()


def test_cada_color_usa_una_familia_permitida_y_un_nombre_unico():
    d = cargar()
    nombres = [c["nombre"] for c in d["colores"]]
    assert len(nombres) == len(set(nombres))
    assert {c["familia"] for c in d["colores"]} <= set(d["familias_color"])
    assert all(re.fullmatch(r"#[0-9A-F]{6}", c["hex"]) for c in d["colores"])


def test_tipos_tienen_rango_y_consulta():
    for nombre, t in cargar()["tipos"].items():
        assert t["gramaje"][0] < t["gramaje"][1], nombre
        assert t["consulta"] and isinstance(t["bucles"], bool), nombre
