"""Rutas del paquete: todo es relativo a project/app/data/."""
from pathlib import Path

DATA = Path(__file__).resolve().parents[1]
DEFINICIONES = DATA / "definiciones"
SALIDA = DATA / "salida"
CACHE = DATA / ".cache"
ELECCIONES = DATA / "elecciones.json"
# db.md vive en la raíz del repositorio del informe (INN)
RAIZ_INN = DATA.parents[2]
DB_MD = RAIZ_INN / "db.md"
