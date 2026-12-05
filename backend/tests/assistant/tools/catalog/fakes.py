from app.assistant.sql.models import QueryResult, ValidatedSql
from app.assistant.tools.catalog.generator import SqlGenerator
from app.assistant.tools.catalog.models import ColumnInfo, DictionaryContext, ExampleInfo, TableInfo
from app.assistant.tools.catalog.service import CatalogService

from ...classifier.fakes import StructuredFakeModel

CONTEXT = DictionaryContext(
    tables=[
        TableInfo(
            name="negocio.v_catalogo",
            description="Catálogo.",
            columns=[
                ColumnInfo(name="familia", type="text", description="Color", example_values=["rojo"], synonyms=["tono"])
            ],
        )
    ],
    examples=[ExampleInfo(question="¿Rojas?", sql="SELECT tela FROM negocio.v_catalogo")],
)
GOOD_SQL = "SELECT tela FROM negocio.v_catalogo"
ROWS = QueryResult(columns=["tela"], rows=[["Lino"], ["Drill"]])


class SqlModel(StructuredFakeModel):
    """Devuelve un SQL distinto en cada llamada, en el orden de `replies`; el último se repite."""

    replies: list[str]

    def with_structured_output(self, schema, **kwargs):  # type: ignore[override]
        from langchain_core.runnables import RunnableLambda

        def respond(messages):
            self.seen.append(messages)
            return schema(sql=self.replies[min(len(self.seen), len(self.replies)) - 1])

        return RunnableLambda(respond)


def sql_model(*replies: str) -> SqlModel:
    return SqlModel(reply=None, replies=list(replies), seen=[])


def service(*replies: str, outcomes: list | None = None, load_error: Exception | None = None):
    """Un CatalogService sin red ni base; `outcomes` son los resultados o errores de cada ejecución."""
    model, ran = sql_model(*(replies or (GOOD_SQL,))), []
    pending = list(outcomes or [ROWS])

    async def embed(question: str) -> list[float]:
        return [0.0]

    async def load(vector: list[float]) -> DictionaryContext:
        if load_error:
            raise load_error
        return CONTEXT

    async def run(query: ValidatedSql) -> QueryResult:
        ran.append(query.text)
        outcome = pending.pop(0) if len(pending) > 1 else pending[0]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    return CatalogService(embed, load, SqlGenerator(model, "Escribes SQL."), run), model, ran
