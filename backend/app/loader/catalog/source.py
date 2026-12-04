import csv
from pathlib import Path

from ..errors import InvalidSource

# Esquema de destino de cada CSV, en el orden que respeta las llaves foráneas.
SCHEMA_OF = {
    "tipos_tejido": "negocio", "fibras": "negocio", "usos": "negocio", "colores": "negocio", "telas": "negocio",
    "tela_fibras": "negocio", "tela_usos": "negocio", "variantes": "negocio",
    "fragmentos": "rag",
}  # fmt: skip
TABLES = tuple(SCHEMA_OF)

# `fragmentos.csv` conserva columnas que la tabla ya no tiene (`id`, `documento_id`) hasta que `data/` genere SQL;
# basta con que traiga estas, que son las que se cargan.
FRAGMENT_COLUMNS = ["tela_id", "seccion", "contenido"]


def csv_path(directory: Path, table: str) -> Path:
    return directory / "csv" / f"{table}.csv"


def read_rows(directory: Path, table: str) -> list[dict[str, str]]:
    with open(csv_path(directory, table), encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def validate_source(directory: Path, expected_columns: dict[str, list[str]]) -> None:
    """Comprueba que cada CSV exista y que su encabezado sea el de las columnas de la tabla.

    En `fragmentos.csv` solo se exigen las columnas que se cargan.
    """
    for table in TABLES:
        path = csv_path(directory, table)
        if not path.is_file():
            raise InvalidSource(f"falta {path}")
        with open(path, encoding="utf-8", newline="") as file:
            header = next(csv.reader(file), [])
        if table == "fragmentos":
            missing = [column for column in FRAGMENT_COLUMNS if column not in header]
            if missing:
                raise InvalidSource(f"{path.name}: faltan las columnas {missing}")
        elif header != expected_columns[table]:
            raise InvalidSource(
                f"{path.name}: el encabezado {header} no coincide con las columnas {expected_columns[table]}"
            )
