from pathlib import Path

from ..errors import InvalidSource
from ..settings import BACKEND_DIR

# Orden de ejecución: `rag.fragmentos` depende de `negocio.telas`.
SEED_FILES = ("01-negocio.sql", "02-rag.sql")
DICTIONARY_SEED = BACKEND_DIR / "db" / "seed" / "diccionario-datos.sql"


def _read(path: Path) -> str:
    if not path.is_file():
        raise InvalidSource(f"falta {path}")
    return path.read_text(encoding="utf-8")


def read_seed(catalog_dir: Path) -> list[str]:
    """Lee los SQL de la semilla del catálogo en orden; falla nombrando el primero que falte."""
    return [_read(catalog_dir / "sql" / name) for name in SEED_FILES]


def read_dictionary_seed(path: Path = DICTIONARY_SEED) -> str:
    return _read(path)
