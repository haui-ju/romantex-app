from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ValuesMode(StrEnum):
    """Cómo se obtienen los valores de ejemplo de una columna desde la base."""

    DISTINCT = "distinct"
    DISTINCT_FROM_LIST = "distinct_from_list"  # la columna es una lista: se listan sus elementos


class _Definition(BaseModel):
    # `forbid` hace que una clave mal escrita en el YAML falle en lugar de ignorarse.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, populate_by_name=True)


class ColumnDefinition(_Definition):
    description: str
    synonyms: list[str] = []
    values: ValuesMode | None = None


class TableDefinition(_Definition):
    """Contenido de un archivo `dictionary/tables/<esquema>.<tabla>.yaml`."""

    schema_name: str = Field(alias="schema")
    name: str
    description: str
    columns: dict[str, ColumnDefinition]

    @property
    def qualified_name(self) -> str:
        return f"{self.schema_name}.{self.name}"


class ExampleDefinition(_Definition):
    question: str
    sql: str
    tables_used: list[str] | None = None


class ExamplesFile(_Definition):
    examples: list[ExampleDefinition]


class Embeddable(BaseModel):
    """Fila del diccionario con el texto que se vectoriza y su embedding (None hasta calcularlo)."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    # Tipo `Any`: la base devuelve el vector como arreglo de numpy y se calcula como `pgvector.Vector`.
    embedding: Any = None

    def embedding_text(self) -> str:
        raise NotImplementedError


class TableEntry(Embeddable):
    schema_name: str
    name: str
    description: str

    def embedding_text(self) -> str:
        return f"{self.schema_name}.{self.name}: {self.description}"


class ColumnEntry(Embeddable):
    table: str  # nombre calificado, por ejemplo negocio.v_catalogo
    name: str
    type: str
    description: str
    example_values: list[str] | None = None
    synonyms: list[str] | None = None

    def embedding_text(self) -> str:
        parts = [f"{self.table}.{self.name} ({self.type}): {self.description}"]
        if self.synonyms:
            parts.append("También se dice: " + ", ".join(self.synonyms) + ".")
        if self.example_values:
            parts.append("Valores: " + ", ".join(self.example_values) + ".")
        return " ".join(parts)


class ExampleEntry(Embeddable):
    question: str
    sql: str
    tables_used: list[str]

    def embedding_text(self) -> str:
        return self.question
