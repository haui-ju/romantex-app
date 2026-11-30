"""Validación del catálogo: definiciones, CSV, fichas, imágenes y manifiesto."""
import itertools
import re

from . import definiciones as D
from . import fichas as F

UMBRAL_SIMILITUD = 0.65


def _palabras(texto):
    return set(re.findall(r"\w+", texto.lower(), re.UNICODE))


def similitud(a, b):
    x, y = _palabras(a), _palabras(b)
    return len(x & y) / len(x | y) if x | y else 0.0


def avisos_similitud(telas, umbral=UMBRAL_SIMILITUD):
    """Avisos de secciones demasiado parecidas entre telas distintas (similitud de palabras)."""
    out = []
    for a, b in itertools.combinations(telas, 2):
        for s in D.SECCIONES:
            sim = similitud(F.seccion(a, s), F.seccion(b, s))
            if sim >= umbral:
                out.append(f"aviso: la sección «{s}» de {a['codigo']} y {b['codigo']} se parece en un {sim:.0%}")
    return out


def validar_definiciones():
    tipos, telas = D.cargar_tipos(), D.cargar_telas()
    return D.validar(tipos, telas), avisos_similitud(telas)


# ------------------------------------------------------------------ validación completa
import csv as _csv
import hashlib
import re as _re

from . import generar as G
from . import manifiesto, rutas

COLUMNAS_OBLIGATORIAS_NO_VACIAS = ("imagen_autor", "imagen_fuente_url", "imagen_licencia")


def validar_csv(salida):
    inc = []
    csv_dir = salida / "csv"
    tab = {}
    for n in G.ORDEN_CARGA:
        f = csv_dir / f"{n}.csv"
        if not f.is_file():
            inc.append(f"falta csv/{n}.csv")
            continue
        with open(f, encoding="utf-8", newline="") as fh:
            lector = _csv.DictReader(fh)
            if lector.fieldnames != G.COLUMNAS[n]:
                inc.append(f"csv/{n}.csv: el encabezado no coincide con db.md")
            tab[n] = list(lector)
    if len(tab) < len(G.ORDEN_CARGA):
        return inc, tab
    ids = {n: {r["id"] for r in tab[n]} for n in ("tipos_tejido", "fibras", "usos", "colores", "telas")}
    for r in tab["telas"]:
        if r["tipo_tejido_id"] not in ids["tipos_tejido"]:
            inc.append(f"telas {r['codigo']}: tipo_tejido_id inexistente")
    for r in tab["tela_fibras"]:
        if r["tela_id"] not in ids["telas"] or r["fibra_id"] not in ids["fibras"]:
            inc.append(f"tela_fibras: referencia inexistente ({r['tela_id']}, {r['fibra_id']})")
    for r in tab["tela_usos"]:
        if r["tela_id"] not in ids["telas"] or r["uso_id"] not in ids["usos"]:
            inc.append(f"tela_usos: referencia inexistente ({r['tela_id']}, {r['uso_id']})")
    familias = set(D.cargar_tipos()["familias_color"])
    for r in tab["colores"]:
        if r["familia"] not in familias:
            inc.append(f"colores {r['nombre']}: familia no permitida")
    skus = set()
    for r in tab["variantes"]:
        if r["tela_id"] not in ids["telas"] or r["color_id"] not in ids["colores"]:
            inc.append(f"variantes {r['sku']}: referencia inexistente")
        if r["sku"] in skus:
            inc.append(f"variantes: SKU repetido {r['sku']}")
        skus.add(r["sku"])
    doc_ids = {r["id"] for r in tab["documentos"]}
    for r in tab["documentos"]:
        if r["tela_id"] not in ids["telas"]:
            inc.append(f"documentos {r['id']}: tela inexistente")
    for r in tab["fragmentos"]:
        if r["documento_id"] not in doc_ids or r["tela_id"] not in ids["telas"]:
            inc.append(f"fragmentos {r['id']}: referencia inexistente")
    pares = [(r["tela_id"], r["color_id"]) for r in tab["variantes"]]
    if len(pares) != len(set(pares)):
        inc.append("variantes: hay combinaciones tela-color repetidas")
    return inc, tab


def validar_fichas(tab, telas):
    """Comprueba el texto de las fichas que saldrá en rag.documentos y rag.fragmentos."""
    inc = []
    if "documentos" not in tab or "fragmentos" not in tab:
        return inc
    tela_id = {r["codigo"]: r["id"] for r in tab["telas"]}
    docs = {r["tela_id"]: r for r in tab["documentos"]}
    frag = {}
    for r in tab["fragmentos"]:
        frag.setdefault(r["documento_id"], []).append(r)
    for t in telas:
        tid = tela_id.get(t["codigo"])
        d = docs.get(tid)
        if d is None:
            inc.append(f"{t['codigo']}: falta su documento en documentos.csv")
            continue
        fs = frag.get(d["id"], [])
        if [f["seccion"] for f in fs] != list(D.SECCIONES):
            inc.append(f"{t['codigo']}: las secciones deben ser {', '.join(D.SECCIONES)} en ese orden")
            continue
        for f in fs:
            n = F.palabras(f["contenido"])
            if not F.PALABRAS_MIN <= n <= F.PALABRAS_MAX:
                inc.append(f"{t['codigo']}: la sección «{f['seccion']}» tiene {n} palabras (de {F.PALABRAS_MIN} a {F.PALABRAS_MAX})")
            if f["contenido"] != F.seccion(t, f["seccion"]):
                inc.append(f"{t['codigo']}: la sección «{f['seccion']}» no coincide con las definiciones; vuelve a ejecutar «generar»")
            if f["tela_id"] != tid:
                inc.append(f"{t['codigo']}: un fragmento apunta a otra tela")
        if d["hash"] != F.hash_ficha(t):
            inc.append(f"{t['codigo']}: el hash del documento no coincide con el texto")
    return inc


def validar_imagenes(salida, tab):
    from PIL import Image

    inc = []
    for v in tab.get("variantes", []):
        for col in COLUMNAS_OBLIGATORIAS_NO_VACIAS:
            if not v[col]:
                inc.append(f"variantes {v['sku']}: «{col}» vacío (faltan las imágenes de su tela)")
                break
        for col, lado in (("imagen_miniatura_url", 400), ("imagen_url", 1200)):
            f = salida / v[col]
            if not f.is_file():
                inc.append(f"falta {v[col]}")
                continue
            im = Image.open(f)
            if lado == 400 and im.size != (400, 400):
                inc.append(f"{v[col]}: mide {im.size} y debe medir 400x400")
            if lado == 1200 and max(im.size) > 1200:
                inc.append(f"{v[col]}: el lado mayor supera 1200 px")
            if im.getexif() or {"exif", "icc_profile", "xmp"} & set(im.info):
                inc.append(f"{v[col]}: conserva metadatos")
    return inc


def validar_manifiesto(salida, tab):
    m = manifiesto.leer(salida)
    if m is None:
        return ["falta manifiesto.json"]
    inc = []
    if not m.get("catalogo_de_demostracion") or "no son datos oficiales" not in m.get("nota", ""):
        inc.append("manifiesto: no declara que el catálogo es de demostración")
    for n, filas in tab.items():
        if m["conteos"].get(n) != len(filas):
            inc.append(f"manifiesto: el conteo de {n} ({m['conteos'].get(n)}) no coincide con el CSV ({len(filas)})")
    for k, h in m["hashes"].items():
        f = salida / k
        if not f.is_file() or manifiesto.sha256(f) != h:
            inc.append(f"manifiesto: el hash de {k} no coincide (vuelve a generar el manifiesto)")
    return inc


def validar_todo(salida=None):
    """Devuelve (incidencias, avisos) de definiciones, CSV, fichas, imágenes y manifiesto."""
    salida = salida or rutas.SALIDA
    tipos, telas = D.cargar_tipos(), D.cargar_telas()
    inc = list(D.validar(tipos, telas))
    avisos = avisos_similitud(telas)
    inc_csv, tab = validar_csv(salida)
    inc += inc_csv
    inc += validar_fichas(tab, telas)
    inc += validar_imagenes(salida, tab)
    inc += validar_manifiesto(salida, tab)
    return inc, avisos
