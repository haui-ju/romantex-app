import csv
from pathlib import Path

ESQUEMA_DE = {
    "tipos_tejido": "negocio", "fibras": "negocio", "usos": "negocio", "colores": "negocio", "telas": "negocio",
    "tela_fibras": "negocio", "tela_usos": "negocio", "variantes": "negocio",
    "documentos": "rag", "fragmentos": "rag",
}
TABLAS = tuple(ESQUEMA_DE)


class OrigenInvalido(Exception):
    pass


def ruta_csv(directorio: Path, tabla: str) -> Path:
    return directorio / "csv" / f"{tabla}.csv"


def leer_filas(directorio: Path, tabla: str) -> list[dict[str, str]]:
    with open(ruta_csv(directorio, tabla), encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def validar_origen(directorio: Path, columnas_esperadas: dict[str, list[str]]) -> None:
    for tabla in TABLAS:
        ruta = ruta_csv(directorio, tabla)
        if not ruta.is_file():
            raise OrigenInvalido(f"falta {ruta}")
        with open(ruta, encoding="utf-8", newline="") as archivo:
            encabezado = next(csv.reader(archivo), [])
        if encabezado != columnas_esperadas[tabla]:
            raise OrigenInvalido(
                f"{ruta.name}: el encabezado {encabezado} no coincide con las columnas {columnas_esperadas[tabla]}"
            )
