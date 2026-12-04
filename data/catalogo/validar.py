"""Validación del catálogo: definiciones, semilla SQL, fichas, imágenes y manifiesto."""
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
from . import generar as G
from . import manifiesto, rutas, semilla_sql

COLUMNAS_OBLIGATORIAS_NO_VACIAS = ("imagen_autor", "imagen_fuente_url", "imagen_licencia")


def tablas_esperadas(salida):
    """Las tablas que generarían las definiciones y los créditos del manifiesto: lo que debe haber en la semilla.

    No se lee el SQL de vuelta: la semilla se compara como texto con la que estas tablas producirían.
    """
    m = manifiesto.leer(salida)
    tab = G.construir(D.cargar_tipos(), D.cargar_telas(), m["semilla"] if m else G.SEMILLA)
    G.aplicar_creditos(tab, m["creditos"] if m else {})
    return tab


def validar_semilla(salida, tab):
    inc = []
    for archivo, esperado in semilla_sql.texto_sql(tab).items():
        f = salida / "sql" / archivo
        if not f.is_file():
            inc.append(f"falta sql/{archivo}")
        elif f.read_text(encoding="utf-8") != esperado:
            inc.append(f"sql/{archivo}: no coincide con las definiciones y los créditos del manifiesto; "
                       "vuelve a ejecutar «generar» (y «imagenes» si ya las tenías)")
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
    for r in tab["fragmentos"]:
        if r["tela_id"] not in ids["telas"]:
            inc.append(f"fragmentos: la tela {r['tela_id']} no existe")
    pares = [(r["tela_id"], r["color_id"]) for r in tab["variantes"]]
    if len(pares) != len(set(pares)):
        inc.append("variantes: hay combinaciones tela-color repetidas")
    return inc


def validar_fichas(tab, telas):
    """Comprueba el texto de las fichas que saldrá en rag.fragmentos."""
    inc = []
    tela_id = {r["codigo"]: r["id"] for r in tab["telas"]}
    frag = {}
    for r in tab["fragmentos"]:
        frag.setdefault(r["tela_id"], []).append(r)
    for t in telas:
        fs = frag.get(tela_id[t["codigo"]], [])
        if [f["seccion"] for f in fs] != list(D.SECCIONES):
            inc.append(f"{t['codigo']}: las secciones deben ser {', '.join(D.SECCIONES)} en ese orden")
            continue
        for f in fs:
            n = F.palabras(f["contenido"])
            if not F.PALABRAS_MIN <= n <= F.PALABRAS_MAX:
                inc.append(f"{t['codigo']}: la sección «{f['seccion']}» tiene {n} palabras (de {F.PALABRAS_MIN} a {F.PALABRAS_MAX})")
            if F.PRECIO_O_STOCK.search(f["contenido"]):
                inc.append(f"{t['codigo']}: la sección «{f['seccion']}» menciona precio o stock, que viven solo en negocio")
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
            inc.append(f"manifiesto: el conteo de {n} ({m['conteos'].get(n)}) no coincide con la semilla ({len(filas)})")
    for k, h in m["hashes"].items():
        f = salida / k
        if not f.is_file() or manifiesto.sha256(f) != h:
            inc.append(f"manifiesto: el hash de {k} no coincide (vuelve a generar el manifiesto)")
    return inc


def validar_todo(salida=None):
    """Devuelve (incidencias, avisos) de definiciones, semilla, fichas, imágenes y manifiesto."""
    salida = salida or rutas.SALIDA
    tipos, telas = D.cargar_tipos(), D.cargar_telas()
    inc = list(D.validar(tipos, telas))
    avisos = avisos_similitud(telas)
    if inc:  # con definiciones inválidas no se pueden construir las tablas esperadas
        return inc, avisos
    tab = tablas_esperadas(salida)
    inc += validar_semilla(salida, tab)
    inc += validar_fichas(tab, telas)
    inc += validar_imagenes(salida, tab)
    inc += validar_manifiesto(salida, tab)
    return inc, avisos
