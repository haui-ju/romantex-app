"""Texto de las fichas técnicas (cuatro secciones por tela): sale como CSV para el esquema rag."""
import re

from . import definiciones as D

PALABRAS_MIN, PALABRAS_MAX = 60, 250


def miles(n):
    return f"{n:,}".replace(",", " ")


def texto_fibras(fibras):
    partes = [f"{pct} % {nombre}" for nombre, pct in fibras.items()]
    return partes[0] if len(partes) == 1 else ", ".join(partes[:-1]) + " y " + partes[-1]


def seccion(t, nombre):
    """Texto de una sección con los datos de la tela (así texto y CSV coinciden siempre)."""
    texto = re.sub(r"\s+", " ", t["textos"][nombre]).strip()
    return texto.format(gramaje=t["gramaje"], ancho=t["ancho"], martindale=miles(t["martindale"]),
                        solidez=t["solidez_luz"], fibras=texto_fibras(t["fibras"]))


def titulo(t):
    return f"Ficha técnica – {t['nombre']}"


def hash_ficha(t):
    """SHA-256 del texto completo de la ficha: si no cambia, el backend no vuelve a calcular los embeddings."""
    import hashlib

    return hashlib.sha256("\n".join(seccion(t, s) for s in D.SECCIONES).encode("utf-8")).hexdigest()


def palabras(texto):
    return len(re.findall(r"\w+", texto, re.UNICODE))
