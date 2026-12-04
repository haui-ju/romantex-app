"""Imágenes de cada variante: foto base elegida, recolor al hex y dos tamaños WebP sin metadatos."""
import io
import json
import urllib.request

import numpy as np
from PIL import Image, ImageOps

from . import candidatas as C
from . import definiciones as D
from . import generar as G
from . import manifiesto, recolor, rutas, semilla_sql

LADO_MINIATURA = 400
LADO_NORMAL = 1200
LADO_TRABAJO = 1200  # la foto base se reduce a esto antes de recolorear (no se agranda)
CALIDAD_MINIATURA, CALIDAD_NORMAL = 75, 80


class SinElecciones(Exception):
    pass


def cargar_elecciones(ruta=None):
    ruta = ruta or rutas.ELECCIONES
    if not ruta.is_file():
        raise SinElecciones(f"falta {ruta.name}: ejecuta «candidatas», elige en la hoja de contacto y guarda el archivo")
    return json.loads(ruta.read_text(encoding="utf-8"))


def pendientes(telas, elecciones):
    return [t["codigo"] for t in telas if t["codigo"] not in elecciones]


def buscar_candidata(eleccion, cache=None):
    """La candidata elegida (con autor, licencia y URLs) desde la caché de candidatas."""
    cache = cache or rutas.CACHE / "candidatas"
    for f in sorted(cache.glob("*.json")):
        for c in json.loads(f.read_text(encoding="utf-8")):
            if c["fuente"] == eleccion["fuente"] and c["id"] == eleccion["id"]:
                return c
    raise KeyError(f"la foto {eleccion['fuente']}:{eleccion['id']} no está en la caché de candidatas")


def descargar_foto(url, abrir=urllib.request.urlopen):
    import hashlib

    carpeta = rutas.CACHE / "fotos"
    carpeta.mkdir(parents=True, exist_ok=True)
    f = carpeta / (hashlib.sha1(url.encode()).hexdigest() + ".bin")
    if f.is_file():
        return f.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": C.AGENTE})
    with abrir(req, timeout=120) as r:
        datos = r.read()
    f.write_bytes(datos)
    return datos


def base_de_trabajo(datos):
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(datos))).convert("RGB")
    img.thumbnail((LADO_TRABAJO, LADO_TRABAJO), Image.LANCZOS)
    return np.asarray(img)


def miniatura(img):
    return ImageOps.fit(img, (LADO_MINIATURA, LADO_MINIATURA), Image.LANCZOS, centering=(0.5, 0.5))


def guardar_webp(img, ruta, calidad):
    # sin exif, icc_profile ni xmp: no se pasan a save()
    img.convert("RGB").save(ruta, "WEBP", quality=calidad, method=4)


def texto_licencia(c):
    return f"{c['licencia']} (color modificado)"


def ejecutar(salida=None, elecciones=None, cache=None, bajar=None, telas=None, solo=None):
    """Genera las imágenes de las telas elegidas. Devuelve (variantes hechas, telas pendientes)."""
    salida = salida or rutas.SALIDA
    telas = telas or D.cargar_telas()
    elecciones = elecciones if elecciones is not None else cargar_elecciones()
    pend = pendientes(telas, elecciones)
    if len(pend) == len(telas):
        raise SinElecciones("ninguna tela tiene foto elegida: " + ", ".join(pend))
    bajar = bajar or descargar_foto
    previo = manifiesto.leer(salida) or {}
    semilla = previo.get("semilla", G.SEMILLA)
    # Las tablas se reconstruyen (son deterministas con la semilla); lo único que no sale de las definiciones son los
    # créditos de las fotos: los de las telas que no se regeneran vienen del manifiesto de la corrida anterior.
    tab = G.construir(D.cargar_tipos(), telas, semilla)
    creditos = dict(previo.get("creditos", {}))
    tel_id = {t["codigo"]: t["id"] for t in tab["telas"]}
    colores = {c["id"]: c for c in tab["colores"]}
    (salida / "imagenes").mkdir(parents=True, exist_ok=True)
    hechas = 0
    for t in telas:
        e = elecciones.get(t["codigo"])
        if e is None or (solo and t["codigo"] not in solo):
            continue
        cand = buscar_candidata(e, cache)
        base = base_de_trabajo(bajar(cand["url_imagen"]))
        for v in tab["variantes"]:
            if v["tela_id"] != tel_id[t["codigo"]]:
                continue
            hex_ = colores[v["color_id"]]["hex"]
            img = Image.fromarray(recolor.recolorear(base, hex_))
            normal = img.copy()
            normal.thumbnail((LADO_NORMAL, LADO_NORMAL), Image.LANCZOS)  # no agranda
            guardar_webp(normal, salida / "imagenes" / f"{v['sku']}.webp", CALIDAD_NORMAL)
            guardar_webp(miniatura(img), salida / "imagenes" / f"{v['sku']}.thumb.webp", CALIDAD_MINIATURA)
            hechas += 1
        creditos[t["codigo"]] = {"autor": cand["autor"], "fuente_url": cand["pagina"], "licencia": texto_licencia(cand)}
    G.aplicar_creditos(tab, creditos)
    semilla_sql.escribir_sql(tab, salida / "sql")
    manifiesto.escribir(tab, semilla, previo.get("fecha") or D.cargar_fecha(), salida)
    return hechas, pend
