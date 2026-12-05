import logging
from collections.abc import Awaitable, Callable

from ..cache import TtlCache, normalize_key
from ..sql import DatabaseUnavailable, QueryResult, RejectedSql, SqlExecutionError, ValidatedSql, validate
from ..telemetry import current_recorder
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

    def __init__(
        self,
        embed: Embed,
        load_context: LoadContext,
        generator: SqlGenerator,
        run: RunSql,
        cache: TtlCache[CatalogAnswer] | None = None,
    ) -> None:
        self._embed = embed
        self._load_context = load_context
        self._generator = generator
        self._run = run
        self._cache = cache

    async def ask(self, question: str) -> CatalogAnswer:
        # La pregunta llega completa (la redacta el modelo del agente), por eso sirve de clave sin mirar la charla.
        key = normalize_key(question)
        if self._cache is not None and (cached := self._cache.get(key)) is not None:
            if (recorder := current_recorder.get()) is not None:
                recorder.add_cache_hit()
            logger.info("consulta del catálogo: salió de la caché")
            return cached
        if self._cache is not None:
            logger.info("consulta del catálogo: no estaba en la caché")
        answer = await self._generate_and_run(question)
        # Solo lo que funcionó: un intento agotado debe poder reintentarse la próxima vez.
        if self._cache is not None and answer.result is not None:
            self._cache.put(key, answer)
        return answer

    async def _generate_and_run(self, question: str) -> CatalogAnswer:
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
