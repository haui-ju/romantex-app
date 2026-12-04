"""Texto de las fichas técnicas (cuatro secciones por tela): sale como filas de rag.fragmentos."""
import re

PALABRAS_MIN, PALABRAS_MAX = 60, 250
# El precio y el stock viven solo en `negocio` y cambian sin recalcular nada: si una ficha los nombrara, quedaría
# desactualizada con su vector.
PRECIO_O_STOCK = re.compile(r"\b(precios?|soles|stock)\b|S/", re.IGNORECASE)


def miles(n):
    return f"{n:,}".replace(",", " ")


def texto_fibras(fibras):
    partes = [f"{pct} % {nombre}" for nombre, pct in fibras.items()]
    return partes[0] if len(partes) == 1 else ", ".join(partes[:-1]) + " y " + partes[-1]


def seccion(t, nombre):
    """Texto de una sección con los datos de la tela (así texto y propiedades coinciden siempre)."""
    texto = re.sub(r"\s+", " ", t["textos"][nombre]).strip()
    return texto.format(gramaje=t["gramaje"], ancho=t["ancho"], martindale=miles(t["martindale"]),
                        solidez=t["solidez_luz"], fibras=texto_fibras(t["fibras"]))


def palabras(texto):
    return len(re.findall(r"\w+", texto, re.UNICODE))
