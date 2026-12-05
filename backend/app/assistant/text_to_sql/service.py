import logging
from collections.abc import Awaitable, Callable

from ..sql.errors import DatabaseUnavailable, RejectedSql, SqlExecutionError
from ..sql.models import QueryResult, ValidatedSql
from ..sql.validator import validate
from .errors import CatalogUnavailable
from .generator import SqlGenerator
from .models import Attempt, CatalogAnswer, DictionaryContext

logger = logging.getLogger("app.catalog")

MAX_ATTEMPTS = 3  # el primero y dos reintentos

Embed = Callable[[str], Awaitable[list[float]]]
LoadContext = Callable[[list[float]], Awaitable[DictionaryContext]]
RunSql = Callable[[ValidatedSql], Awaitable[QueryResult]]


class CatalogService:
    """Texto a SQL: recuperar del diccionario → generar → validar → ejecutar, corrigiendo hasta dos veces."""

    def __init__(self, embed: Embed, load_context: LoadContext, generator: SqlGenerator, run: RunSql) -> None:
        self._embed = embed
        self._load_context = load_context
        self._generator = generator
        self._run = run

    async def ask(self, question: str) -> CatalogAnswer:
        context = await self._load_context(await self._embed(question))
        attempts: list[Attempt] = []
        for number in range(1, MAX_ATTEMPTS + 1):
            sql = await self._generator.generate(question, context, attempts)
            try:
                result = await self._run(validate(sql))
            except DatabaseUnavailable as error:
                raise CatalogUnavailable(str(error)) from error
            except (RejectedSql, SqlExecutionError) as error:
                # Ni la pregunta ni el SQL van al log: el detalle se ve en LangSmith.
                logger.info("intento %d de consulta fallido: %s", number, type(error).__name__)
                attempts.append(Attempt(sql=sql, error=str(error)))
            else:
                return CatalogAnswer(attempts=[*attempts, Attempt(sql=sql)], result=result)
        return CatalogAnswer(attempts=attempts)
