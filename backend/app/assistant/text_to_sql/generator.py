from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from .models import Attempt, ColumnInfo, DictionaryContext, SqlQuery


def _column(column: ColumnInfo) -> str:
    parts = [f"- {column.name} ({column.type}): {column.description}"]
    if column.synonyms:
        parts.append(f"También se dice: {', '.join(column.synonyms)}.")
    if column.example_values:
        parts.append(f"Valores: {', '.join(column.example_values)}.")
    return " ".join(parts)


def describe(context: DictionaryContext) -> str:
    """El diccionario recuperado, como texto para el modelo."""
    tables = [
        "\n".join([f"## {table.name}", table.description, *(_column(column) for column in table.columns)])
        for table in context.tables
    ]
    examples = [f"Pregunta: {example.question}\nSQL: {example.sql}" for example in context.examples]
    return "\n\n".join(["# Diccionario de datos", *tables, "# Ejemplos parecidos", *examples])


class SqlGenerator:
    """Pide al modelo del SQL una consulta para la pregunta, con salida estructurada."""

    def __init__(self, model: BaseChatModel, prompt: str) -> None:
        self._model = model.with_structured_output(SqlQuery, method="function_calling")
        self._prompt = prompt

    async def generate(self, question: str, context: DictionaryContext, previous: list[Attempt]) -> str:
        request = f"Pregunta: {question}"
        if previous:
            last = previous[-1]
            request += f"\n\nIntento anterior:\n{last.sql}\nError: {last.error}"
        messages = [SystemMessage(f"{self._prompt}\n\n{describe(context)}"), HumanMessage(request)]
        return SqlQuery.model_validate(await self._model.ainvoke(messages)).sql
