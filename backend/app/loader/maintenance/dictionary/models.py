from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class ValuesMode(StrEnum):
    """Cómo se obtienen de los datos los valores de ejemplo de una columna (diccionario_datos.columnas.modo_valores)."""

    DISTINCT = "distintos"
    DISTINCT_FROM_LIST = "distintos_de_lista"  # la columna es una lista: se listan sus elementos


class _Row(BaseModel):
    model_config = ConfigDict(frozen=True)


class ColumnEntry(_Row):
    id: int
    name: str
    type: str
    description: str
    example_values: list[str] | None
    synonyms: list[str] | None
    values_mode: ValuesMode | None


class TableEntry(_Row):
    id: int
    schema_name: str
    name: str
    description: str
    columns: list[ColumnEntry]

    @property
    def qualified_name(self) -> str:
        return f"{self.schema_name}.{self.name}"


class Pending(_Row):
    """Una fila del diccionario que espera su vector; `version` detecta si alguien la cambió mientras se calculaba."""

    table: str
    id: int
    version: str
    text: str


def table_text(name: str, description: str) -> str:
    return f"{name}: {description}"


def column_text(table: str, column: ColumnEntry) -> str:
    parts = [f"{table}.{column.name} ({column.type}): {column.description}"]
    if column.synonyms:
        parts.append("También se dice: " + ", ".join(column.synonyms) + ".")
    if column.example_values:
        parts.append("Valores: " + ", ".join(column.example_values) + ".")
    return " ".join(parts)
