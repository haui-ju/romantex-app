import os
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict

from .errors import IncompleteSettings

DEFAULT_CATALOG_DIR = Path(__file__).resolve().parents[3] / "data" / "salida"


class LoaderSettings(BaseSettings):
    """Configuración de la carga, leída de variables de entorno (los nombres no cambian)."""

    model_config = SettingsConfigDict(frozen=True, populate_by_name=True, str_strip_whitespace=True, extra="ignore")

    loader_database_url: str = Field("", alias="DATABASE_URL_CARGA")
    sql_reader_database_url: str = Field("", alias="DATABASE_URL_SQL_LECTOR")
    openai_api_key: str = Field("", alias="OPENAI_API_KEY")
    cdn_base_url: str = Field("", alias="CDN_BASE_URL")
    catalog_dir: Path = Field(DEFAULT_CATALOG_DIR, alias="CATALOGO_DIR")

    @field_validator("cdn_base_url")
    @classmethod
    def _strip_trailing_slash(cls, value: str) -> str:
        return value.rstrip("/")

    @field_validator("catalog_dir", mode="before")
    @classmethod
    def _empty_means_default(cls, value: Any) -> Any:
        return value if str(value).strip() else DEFAULT_CATALOG_DIR

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        # Solo se usan los valores que se pasan a mano: `from_env` decide de dónde salen,
        # así las pruebas no dependen del entorno real.
        return (init_settings,)

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "LoaderSettings":
        env = os.environ if env is None else env
        values = {
            field.alias: env[field.alias] for field in cls.model_fields.values() if field.alias and field.alias in env
        }
        return cls.model_validate(values)

    def require(self, *fields: str) -> None:
        """Falla nombrando las variables de entorno que faltan entre los campos pedidos."""
        missing = [type(self).model_fields[name].alias for name in fields if not getattr(self, name)]
        if missing:
            raise IncompleteSettings("falta la variable de entorno " + ", ".join(str(name) for name in missing))
