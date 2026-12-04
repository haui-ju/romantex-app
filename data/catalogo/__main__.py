"""Punto de entrada: python -m catalogo <subcomando>."""
import argparse
import sys

SUBCOMANDOS = {
    "generar": "Genera la semilla SQL (incluido el texto de las fichas para el RAG) y el manifiesto a partir de las definiciones",
    "candidatas": "Busca fotos base candidatas (Openverse y Wikimedia Commons) y escribe la hoja de contacto",
    "imagenes": "Construye las imágenes WebP de cada variante a partir de las elecciones",
    "validar": "Valida definiciones, semilla SQL, fichas, imágenes y manifiesto",
    "todo": "Ejecuta generar, imagenes y validar en orden",
}


def construir_parser():
    p = argparse.ArgumentParser(prog="python -m catalogo", description="Catálogo de demostración de ROMANTEX")
    sub = p.add_subparsers(dest="comando", metavar="subcomando")
    for nombre, ayuda in SUBCOMANDOS.items():
        sp = sub.add_parser(nombre, help=ayuda, description=ayuda)
        if nombre in ("generar", "todo"):
            sp.add_argument("--semilla", type=int, default=None, help="semilla del precio y el stock")
            sp.add_argument("--fecha", default=None, help="fecha del manifiesto (AAAA-MM-DD)")
        if nombre in ("candidatas",):
            sp.add_argument("--refrescar", action="store_true", help="ignora la caché de candidatas")
            sp.add_argument("--telas", default=None, help="códigos separados por coma; solo esas telas se vuelven a elegir")
        if nombre == "imagenes":
            sp.add_argument("--telas", default=None, help="códigos separados por coma; solo se regeneran esas telas")
        if nombre == "validar":
            sp.add_argument("--solo-definiciones", action="store_true", help="valida solo las definiciones")
    return p


def main(argv=None):
    p = construir_parser()
    a = p.parse_args(argv)
    if not a.comando:
        p.print_help()
        return 0
    from . import comandos
    return comandos.ejecutar(a)


if __name__ == "__main__":
    sys.exit(main())
