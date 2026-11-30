"""Manifiesto del catálogo: semilla, fecha, conteos, hashes y créditos de imagen."""
import hashlib
import json

from . import generar as G
from . import rutas

NOTA = ("Catálogo de demostración: se basa en el tipo de telas que vende ROMANTEX S.A.C., pero no son datos oficiales "
        "de la empresa.")


def sha256(ruta):
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def hashes(salida=None):
    salida = salida or rutas.SALIDA
    out = {}
    for sub in ("csv", "imagenes"):
        for f in sorted((salida / sub).glob("*")) if (salida / sub).is_dir() else []:
            if f.is_file():
                out[f"{sub}/{f.name}"] = sha256(f)
    return out


def creditos(salida=None):
    """Un crédito por foto base (por tela), tomado de variantes.csv."""
    salida = salida or rutas.SALIDA
    telas = {t["id"]: t["codigo"] for t in G.leer_csv("telas", salida / "csv")}
    out = {}
    for v in G.leer_csv("variantes", salida / "csv"):
        if v["imagen_autor"]:
            out.setdefault(telas[v["tela_id"]], {
                "autor": v["imagen_autor"], "fuente_url": v["imagen_fuente_url"], "licencia": v["imagen_licencia"]})
    return dict(sorted(out.items()))


def construir(semilla, fecha, salida=None):
    salida = salida or rutas.SALIDA
    conteos = {n: len(G.leer_csv(n, salida / "csv")) for n in G.ORDEN_CARGA}
    return {
        "catalogo_de_demostracion": True,
        "conteos": conteos,
        "creditos": creditos(salida),
        "fecha": fecha,
        "hashes": hashes(salida),
        "nota": NOTA,
        "semilla": semilla,
    }


def escribir(semilla, fecha, salida=None):
    salida = salida or rutas.SALIDA
    m = construir(semilla, fecha, salida)
    (salida / "manifiesto.json").write_text(json.dumps(m, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                                            encoding="utf-8")
    return m


def leer(salida=None):
    f = (salida or rutas.SALIDA) / "manifiesto.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None
