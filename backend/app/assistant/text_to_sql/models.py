from pydantic import BaseModel, ConfigDict, Field

from ..sql.models import QueryResult


class _Model(BaseModel):
    model_config = ConfigDict(frozen=True)


class ColumnInfo(_Model):
    name: str
    type: str
    description: str
    example_values: list[str] | None = None
    synonyms: list[str] | None = None


class TableInfo(_Model):
    name: str  # con su esquema, por ejemplo negocio.v_catalogo
    description: str
    columns: list[ColumnInfo]


class ExampleInfo(_Model):
    question: str
    sql: str


class DictionaryContext(_Model):
    """Lo que se recuperó del diccionario de datos para una pregunta."""

    tables: list[TableInfo]
    examples: list[ExampleInfo]


class SqlQuery(BaseModel):
    """Salida estructurada que se le pide al modelo del SQL."""

    sql: str = Field(description="Una sola consulta SELECT de PostgreSQL")


class Attempt(_Model):
    sql: str
    error: str | None = None


class CatalogAnswer(_Model):
    """Los intentos en orden y, si alguno funcionó, sus filas."""

    attempts: list[Attempt]
    result: QueryResult | None = None
