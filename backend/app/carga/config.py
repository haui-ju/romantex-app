import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

CATALOGO_POR_DEFECTO = Path(__file__).resolve().parents[3] / "data" / "salida"

VARIABLES = {
    "url_carga": "DATABASE_URL_CARGA",
    "url_sql_lector": "DATABASE_URL_SQL_LECTOR",
    "openai_api_key": "OPENAI_API_KEY",
}


class ConfiguracionIncompleta(Exception):
    pass


@dataclass(frozen=True)
class Config:
    url_carga: str = ""
    url_sql_lector: str = ""
    openai_api_key: str = ""
    cdn_base_url: str = ""
    catalogo_dir: Path = CATALOGO_POR_DEFECTO

    @classmethod
    def desde_entorno(cls, entorno: Mapping[str, str] = os.environ) -> "Config":
        valores = {campo: entorno.get(variable, "").strip() for campo, variable in VARIABLES.items()}
        catalogo = entorno.get("CATALOGO_DIR", "").strip()
        return cls(
            **valores,
            cdn_base_url=entorno.get("CDN_BASE_URL", "").strip().rstrip("/"),
            catalogo_dir=Path(catalogo) if catalogo else CATALOGO_POR_DEFECTO,
        )

    def exigir(self, *campos: str) -> None:
        faltan = [VARIABLES[campo] for campo in campos if not getattr(self, campo)]
        if faltan:
            raise ConfiguracionIncompleta("falta la variable de entorno " + ", ".join(faltan))
