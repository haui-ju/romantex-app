from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict

from .errors import IncompleteSettings

BACKEND_DIR = Path(__file__).resolve().parents[2]
DEFAULT_CATALOG_DIR = Path(__file__).resolve().parents[3] / "data" / "salida"


class LoaderSettings(BaseSettings):
    """Configuración de la carga, leída de variables de entorno (los nombres no cambian)."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        frozen=True,
        populate_by_name=True,
        str_strip_whitespace=True,
        extra="ignore",
    )

    loader_database_url: str = Field(default="", alias="DATABASE_URL_CARGA")
    sql_reader_database_url: str = Field(default="", alias="DATABASE_URL_SQL_LECTOR")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    embedding_model: str = Field(default="", alias="EMBEDDING_MODEL")
    app_user: str = Field(default="app", alias="DB_APP_USER")
    cdn_base_url: str = Field(default="", alias="CDN_BASE_URL")
    catalog_dir: Path = Field(default=DEFAULT_CATALOG_DIR, alias="CATALOGO_DIR")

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
        # Prioridad: lo que se pasa a mano, luego las variables reales del entorno (en AWS las inyecta ECS)
        # y por último backend/.env (solo para desarrollo local).
        return (init_settings, env_settings, dotenv_settings)

    @property
    def sql_reader_user(self) -> str:
        """Nombre del usuario de solo lectura: sale de su URL de conexión, no se repite en otra variable."""
        return urlsplit(self.sql_reader_database_url).username or ""

    def require(self, *fields: str) -> None:
        """Falla nombrando las variables de entorno que faltan entre los campos pedidos."""
        missing = [type(self).model_fields[name].alias for name in fields if not getattr(self, name)]
        if missing:
            raise IncompleteSettings("falta la variable de entorno " + ", ".join(str(name) for name in missing))
