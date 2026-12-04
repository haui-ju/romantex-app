"""Genera la semilla SQL de negocio y de rag a partir de las definiciones (reproducible con semilla)."""
import random
import re
import unicodedata

from . import definiciones as D
from . import fichas, manifiesto, rutas, semilla_sql
from . import tablas as T

SEMILLA = 20261129


def slug(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", t).strip("-").upper()


def sku(codigo, color):
    return f"{codigo}-{slug(color)}"


def construir(tipos, telas, semilla=SEMILLA):
    """Devuelve {tabla: [filas como dict]} con ids estables (orden de las definiciones)."""
    azar = random.Random(semilla)
    t_id = {n: i for i, n in enumerate(tipos["tipos"], 1)}
    f_id = {n: i for i, n in enumerate(tipos["fibras"], 1)}
    u_id = {n: i for i, n in enumerate(tipos["usos"], 1)}
    c_cat = {c["nombre"]: c for c in tipos["colores"]}
    c_id = {n: i for i, n in enumerate(c_cat, 1)}
    tab = {k: [] for k in T.COLUMNAS}
    for n, i in t_id.items():
        tab["tipos_tejido"].append({"id": i, "nombre": n.capitalize(), "descripcion": tipos["tipos"][n]["descripcion"]})
    for n, i in f_id.items():
        tab["fibras"].append({"id": i, "nombre": n})
    for n, i in u_id.items():
        tab["usos"].append({"id": i, "nombre": n})
    for n, i in c_id.items():
        c = c_cat[n]
        tab["colores"].append({"id": i, "nombre": n, "familia": c["familia"], "hex": c["hex"].upper(), "tono": c["tono"]})
    vid = 0
    for i, t in enumerate(telas, 1):
        tab["telas"].append({
            "id": i, "codigo": t["codigo"], "nombre": t["nombre"], "tipo_tejido_id": t_id[t["tipo"]],
            "gramaje_gm2": t["gramaje"], "ancho_cm": t["ancho"], "martindale_ciclos": t["martindale"],
            "solidez_luz": t["solidez_luz"], "repelente_agua": t["repelente_agua"], "antimanchas": t["antimanchas"],
            "apto_mascotas": t["apto_mascotas"], "apto_exterior": t["apto_exterior"], "lavado": t["lavado"],
            "descripcion_corta": t["descripcion_corta"]})
        for f, pct in t["fibras"].items():
            tab["tela_fibras"].append({"tela_id": i, "fibra_id": f_id[f], "porcentaje": pct})
        for u in t["usos"]:
            tab["tela_usos"].append({"tela_id": i, "uso_id": u_id[u]})
        for s_ in D.SECCIONES:
            tab["fragmentos"].append({"tela_id": i, "seccion": s_, "contenido": fichas.seccion(t, s_)})
        for color in t["colores"]:
            vid += 1
            precio = round(t["precio_base"] * (1 + azar.uniform(-0.08, 0.08)), 2)
            stock = round(azar.uniform(20, 400), 1)
            s = sku(t["codigo"], color)
            tab["variantes"].append({
                "id": vid, "sku": s, "tela_id": i, "color_id": c_id[color], "precio_metro": f"{precio:.2f}",
                "stock_metros": f"{stock:.1f}", "activo": True, "imagen_miniatura_url": f"imagenes/{s}.thumb.webp",
                "imagen_url": f"imagenes/{s}.webp", "imagen_autor": "", "imagen_fuente_url": "", "imagen_licencia": ""})
    return tab


def aplicar_creditos(tab, creditos):
    """Pone autor, fuente y licencia de la foto base en las variantes de cada tela con crédito."""
    codigo = {t["id"]: t["codigo"] for t in tab["telas"]}
    for v in tab["variantes"]:
        c = creditos.get(codigo[v["tela_id"]])
        if c:
            v["imagen_autor"], v["imagen_fuente_url"], v["imagen_licencia"] = c["autor"], c["fuente_url"], c["licencia"]


def generar(semilla=None):
    tipos, telas = D.cargar_tipos(), D.cargar_telas()
    inc = D.validar(tipos, telas)
    if inc:
        raise D.ErrorDefinicion("; ".join(inc))
    tab = construir(tipos, telas, semilla if semilla is not None else SEMILLA)
    previo = manifiesto.leer()  # regenerar no borra los créditos de las fotos ya hechas
    aplicar_creditos(tab, previo["creditos"] if previo else {})
    semilla_sql.escribir_sql(tab, rutas.SALIDA / "sql")
    return tab, telas
