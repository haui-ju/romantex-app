"""Genera los CSV de negocio y de rag a partir de las definiciones (reproducible con semilla)."""
import csv
import random
import re
import unicodedata

from . import definiciones as D
from . import fichas
from . import rutas

SEMILLA = 20261129
# Columnas de db.md §4.1 (el CSV de variantes y el resto incluyen `id` cuando la tabla lo tiene).
COLUMNAS = {
    "tipos_tejido": ["id", "nombre", "descripcion"],
    "telas": ["id", "codigo", "nombre", "tipo_tejido_id", "gramaje_gm2", "ancho_cm", "martindale_ciclos", "solidez_luz",
              "repelente_agua", "antimanchas", "apto_mascotas", "apto_exterior", "lavado", "descripcion_corta"],
    "fibras": ["id", "nombre"],
    "tela_fibras": ["tela_id", "fibra_id", "porcentaje"],
    "usos": ["id", "nombre"],
    "tela_usos": ["tela_id", "uso_id"],
    "colores": ["id", "nombre", "familia", "hex", "tono"],
    "variantes": ["id", "sku", "tela_id", "color_id", "precio_metro", "stock_metros", "activo", "imagen_miniatura_url",
                  "imagen_url", "imagen_autor", "imagen_fuente_url", "imagen_licencia"],
    # esquema rag: el CSV lleva el texto; los embeddings y el tsv los calcula el backend al cargar
    "documentos": ["id", "tela_id", "titulo", "hash"],
    "fragmentos": ["id", "documento_id", "tela_id", "seccion", "contenido"],
}
ORDEN_CARGA = ["tipos_tejido", "fibras", "usos", "colores", "telas", "tela_fibras", "tela_usos", "variantes", "documentos",
               "fragmentos"]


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
    tab = {k: [] for k in COLUMNAS}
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
        tab["documentos"].append({"id": i, "tela_id": i, "titulo": fichas.titulo(t), "hash": fichas.hash_ficha(t)})
        for s_ in D.SECCIONES:
            tab["fragmentos"].append({"id": len(tab["fragmentos"]) + 1, "documento_id": i, "tela_id": i, "seccion": s_,
                                      "contenido": fichas.seccion(t, s_)})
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


def _celda(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    return v


def escribir_csv(tab, destino=None):
    destino = destino or rutas.SALIDA / "csv"
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in ORDEN_CARGA:
        with open(destino / f"{nombre}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNAS[nombre], lineterminator="\n")
            w.writeheader()
            for fila in tab[nombre]:
                w.writerow({k: _celda(v) for k, v in fila.items()})
    return destino


def leer_csv(nombre, carpeta=None):
    with open((carpeta or rutas.SALIDA / "csv") / f"{nombre}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def generar(semilla=None):
    tipos, telas = D.cargar_tipos(), D.cargar_telas()
    inc = D.validar(tipos, telas)
    if inc:
        raise D.ErrorDefinicion("; ".join(inc))
    tab = construir(tipos, telas, semilla if semilla is not None else SEMILLA)
    escribir_csv(tab)
    return tab, telas
