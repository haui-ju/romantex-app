"""Manifiesto del catálogo: semilla, fecha, conteos, hashes y créditos de imagen."""
import hashlib
import json

from . import rutas
from . import tablas as T

NOTA = ("Catálogo de demostración: se basa en el tipo de telas que vende ROMANTEX S.A.C., pero no son datos oficiales "
        "de la empresa.")


def sha256(ruta):
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def hashes(salida=None):
    salida = salida or rutas.SALIDA
    out = {}
    for sub in ("sql", "imagenes"):
        for f in sorted((salida / sub).glob("*")) if (salida / sub).is_dir() else []:
            if f.is_file():
                out[f"{sub}/{f.name}"] = sha256(f)
    return out


def creditos(tab):
    """Un crédito por foto base (por tela), tomado de las variantes."""
    telas = {t["id"]: t["codigo"] for t in tab["telas"]}
    out = {}
    for v in tab["variantes"]:
        if v["imagen_autor"]:
            out.setdefault(telas[v["tela_id"]], {
                "autor": v["imagen_autor"], "fuente_url": v["imagen_fuente_url"], "licencia": v["imagen_licencia"]})
    return dict(sorted(out.items()))


def construir(tab, semilla, fecha, salida=None):
    salida = salida or rutas.SALIDA
    return {
        "catalogo_de_demostracion": True,
        "conteos": {nombre: len(tab[nombre]) for nombre in T.TABLAS},
        "creditos": creditos(tab),
        "fecha": fecha,
        "hashes": hashes(salida),
        "nota": NOTA,
        "semilla": semilla,
    }


def escribir(tab, semilla, fecha, salida=None):
    salida = salida or rutas.SALIDA
    m = construir(tab, semilla, fecha, salida)
    (salida / "manifiesto.json").write_text(json.dumps(m, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                                            encoding="utf-8")
    return m


def leer(salida=None):
    f = (salida or rutas.SALIDA) / "manifiesto.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None
