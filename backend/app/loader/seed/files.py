from pathlib import Path

from ..errors import InvalidSource

# Orden de ejecución: `rag.fragmentos` depende de `negocio.telas`.
SEED_FILES = ("01-negocio.sql", "02-rag.sql")


def read_seed(catalog_dir: Path) -> list[str]:
    """Lee los SQL de la semilla en orden; falla nombrando el primero que falte."""
    texts = []
    for name in SEED_FILES:
        path = catalog_dir / "sql" / name
        if not path.is_file():
            raise InvalidSource(f"falta {path}")
        texts.append(path.read_text(encoding="utf-8"))
    return texts
