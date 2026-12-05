from typing import Any

from pydantic import BaseModel, ConfigDict


class ValidatedSql(BaseModel):
    """SQL que pasó el validador. Solo `validate` lo construye: el ejecutor no acepta texto suelto."""

    model_config = ConfigDict(frozen=True)

    text: str


class QueryResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    columns: list[str]
    rows: list[list[Any]]
