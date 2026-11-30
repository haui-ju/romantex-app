"""Carga y validación de las definiciones curadas (tipos.yaml y telas.yaml)."""
import re
from pathlib import Path

import yaml

from . import rutas

SECCIONES = ("descripcion", "usos", "especificaciones", "cuidado")
CAMPOS = ("codigo", "nombre", "tipo", "fibras", "gramaje", "ancho", "martindale", "solidez_luz", "repelente_agua",
          "antimanchas", "apto_mascotas", "apto_exterior", "lavado", "descripcion_corta", "usos", "precio_base",
          "colores", "textos")
MARTINDALE_INTENSO = 30000
RE_CODIGO = re.compile(r"[A-Z]{3}-[A-Z]{3}")
RE_HEX = re.compile(r"#[0-9A-Fa-f]{6}")


class ErrorDefinicion(Exception):
    """Definiciones que no se pueden cargar (falta un campo o el archivo)."""


def cargar_tipos(ruta=None):
    return yaml.safe_load(Path(ruta or rutas.DEFINICIONES / "tipos.yaml").read_text(encoding="utf-8"))


def cargar_fecha(ruta=None):
    d = yaml.safe_load(Path(ruta or rutas.DEFINICIONES / "telas.yaml").read_text(encoding="utf-8"))
    return str(d.get("fecha") or "")


def cargar_telas(ruta=None):
    d = yaml.safe_load(Path(ruta or rutas.DEFINICIONES / "telas.yaml").read_text(encoding="utf-8"))
    telas = d.get("telas") or []
    for i, t in enumerate(telas, 1):
        nombre = t.get("codigo") or t.get("nombre") or f"tela n.º {i}"
        for campo in CAMPOS:
            if campo not in t or t[campo] is None:
                raise ErrorDefinicion(f"{nombre}: falta el campo «{campo}»")
    return telas


def validar(tipos, telas):
    """Devuelve la lista de incidencias de las definiciones (vacía si todo está bien)."""
    inc = []
    familias = set(tipos["familias_color"])
    catalogo = {c["nombre"]: c for c in tipos["colores"]}
    for c in tipos["colores"]:
        if c["familia"] not in familias:
            inc.append(f"color «{c['nombre']}»: familia «{c['familia']}» no permitida")
        if not RE_HEX.fullmatch(c["hex"]):
            inc.append(f"color «{c['nombre']}»: hex «{c['hex']}» no válido")
        if c["tono"] not in tipos["tonos"]:
            inc.append(f"color «{c['nombre']}»: tono «{c['tono']}» no válido")
    codigos, nombres = set(), set()
    for t in telas:
        n = t["codigo"]
        if not RE_CODIGO.fullmatch(n):
            inc.append(f"{n}: el código debe tener formato AAA-AAA en mayúsculas")
        if n in codigos:
            inc.append(f"{n}: código repetido")
        codigos.add(n)
        if t["nombre"] in nombres:
            inc.append(f"{n}: nombre repetido «{t['nombre']}»")
        nombres.add(t["nombre"])
        tipo = tipos["tipos"].get(t["tipo"])
        if tipo is None:
            inc.append(f"{n}: tipo de tejido «{t['tipo']}» no existe en tipos.yaml")
        else:
            lo, hi = tipo["gramaje"]
            if not lo <= t["gramaje"] <= hi:
                inc.append(f"{n}: gramaje {t['gramaje']} fuera del rango {lo}-{hi} de «{t['tipo']}»")
        suma = sum(t["fibras"].values())
        if suma != 100:
            inc.append(f"{n}: las fibras suman {suma} y deben sumar 100")
        for f in t["fibras"]:
            if f not in tipos["fibras"]:
                inc.append(f"{n}: fibra «{f}» no está en el catálogo de fibras")
        for u in t["usos"]:
            if u not in tipos["usos"]:
                inc.append(f"{n}: uso «{u}» no está en el catálogo de usos")
        if not 1 <= t["solidez_luz"] <= 8:
            inc.append(f"{n}: la solidez a la luz debe estar entre 1 y 8")
        if t["apto_exterior"] and (t["solidez_luz"] < 6 or not t["repelente_agua"]):
            inc.append(f"{n}: una tela apta para exterior necesita solidez a la luz de 6 o más y ser repelente al agua")
        if t["apto_mascotas"]:
            if t["martindale"] < MARTINDALE_INTENSO:
                inc.append(f"{n}: una tela apta para mascotas necesita {MARTINDALE_INTENSO} ciclos Martindale o más")
            if tipo and tipo["bucles"]:
                inc.append(f"{n}: una tela apta para mascotas no puede ser de un tejido con bucles")
        colores = t["colores"]
        if len(set(colores)) != len(colores):
            inc.append(f"{n}: la paleta repite colores (la combinación tela-color debe ser única)")
        if not 8 <= len(colores) <= 12:
            inc.append(f"{n}: la paleta tiene {len(colores)} colores y debe tener entre 8 y 12")
        for c in colores:
            if c not in catalogo:
                inc.append(f"{n}: el color «{c}» no está en el catálogo de colores")
        for s in SECCIONES:
            if not (t["textos"].get(s) or "").strip():
                inc.append(f"{n}: falta el texto de la sección «{s}»")
    return inc
