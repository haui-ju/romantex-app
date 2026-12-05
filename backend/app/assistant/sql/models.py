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

    def to_text(self, max_rows: int | None = None) -> str:
        """Encabezado, filas separadas por «|» y cuántas son; con `max_rows`, solo las primeras."""
        shown = self.rows[:max_rows]
        count = f"{len(shown)} de {len(self.rows)}" if len(shown) < len(self.rows) else str(len(self.rows))
        lines = [" | ".join(self.columns), *(" | ".join(str(value) for value in row) for row in shown)]
        return "\n".join([*lines, f"({count} filas)"])
