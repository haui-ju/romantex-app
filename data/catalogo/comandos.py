"""Despacho de subcomandos."""
import json
import sys

from . import definiciones as D
from . import rutas
from . import candidatas, generar, hoja, imagenes, manifiesto, validar


def _imprimir(incidencias, avisos):
    for i in incidencias:
        print(f"ERROR: {i}")
    for a in avisos:
        print(a)


def cmd_generar(a):
    tab, telas = generar.generar(a.semilla)
    semilla = a.semilla if a.semilla is not None else generar.SEMILLA
    m = manifiesto.escribir(tab, semilla, a.fecha or D.cargar_fecha())
    print(f"generadas {m['conteos']['telas']} telas y {m['conteos']['variantes']} variantes en salida/")
    return 0


def cmd_validar(a):
    if getattr(a, "solo_definiciones", False):
        inc, avisos = validar.validar_definiciones()
        _imprimir(inc, avisos)
        print("definiciones sin incidencias" if not inc else f"{len(inc)} incidencia(s)")
        return 1 if inc else 0
    inc, avisos = validar.validar_todo()
    _imprimir(inc, avisos)
    print("catálogo válido: sin incidencias" if not inc else f"{len(inc)} incidencia(s)")
    return 1 if inc else 0


def cmd_candidatas(a):
    solo = [c.strip().upper() for c in a.telas.split(",")] if a.telas else None
    por_tela = candidatas.candidatas_por_tela(refrescar=a.refrescar, solo=solo)
    previas = {}
    if solo and rutas.ELECCIONES.is_file():  # se conservan las elecciones de las demás telas
        previas = {k: v for k, v in json.loads(rutas.ELECCIONES.read_text(encoding="utf-8")).items() if k not in solo}
    f = hoja.escribir_hoja(por_tela, previas=previas)
    sin = [c for c, v in por_tela.items() if not v]
    print(f"hoja de contacto: {f}")
    if sin:
        print("aviso: telas sin candidatas: " + ", ".join(sin))
    print("Elige una foto por tela, descarga elecciones.json y guárdalo en la carpeta data/.")
    return 0


def cmd_imagenes(a):
    try:
        solo = [c.strip().upper() for c in a.telas.split(",")] if getattr(a, "telas", None) else None
        hechas, pend = imagenes.ejecutar(solo=solo)
    except imagenes.SinElecciones as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 3
    print(f"imágenes generadas para {hechas} variantes")
    if pend:
        print("telas pendientes de elección: " + ", ".join(pend))
        return 3
    return 0


def cmd_todo(a):
    for paso in (cmd_generar, cmd_imagenes, cmd_validar):
        r = paso(a)
        if r:
            return r
    return 0


COMANDOS = {"generar": cmd_generar, "candidatas": cmd_candidatas, "imagenes": cmd_imagenes,
            "validar": cmd_validar, "todo": cmd_todo}


def ejecutar(a):
    f = COMANDOS.get(a.comando)
    if f is None:
        print(f"subcomando «{a.comando}» aún sin implementar", file=sys.stderr)
        return 1
    try:
        return f(a)
    except D.ErrorDefinicion as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
