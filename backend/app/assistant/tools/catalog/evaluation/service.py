import asyncio

from ....sql import QueryResult, validate
from ..service import CatalogService, RunSql
from .models import CaseResult, SqlCase

MAX_CONCURRENT_CASES = 4


def _hashable(value: object) -> object:
    # Una columna puede traer listas (arreglos de PostgreSQL), que no se pueden meter en un conjunto.
    return tuple(value) if isinstance(value, list) else value


def matches(reference: QueryResult, generated: QueryResult) -> bool:
    """¿Alguna columna generada trae exactamente los valores clave de la referencia?

    Se comparan datos y no texto SQL: dos consultas distintas pueden ser igual de correctas.
    """
    expected = {_hashable(row[0]) for row in reference.rows}
    return any({_hashable(row[index]) for row in generated.rows} == expected for index in range(len(generated.columns)))


async def evaluate(catalog: CatalogService, run_reference: RunSql, cases: list[SqlCase]) -> list[CaseResult]:
    slots = asyncio.Semaphore(MAX_CONCURRENT_CASES)

    async def run(case: SqlCase) -> CaseResult:
        async with slots:
            try:
                reference = await run_reference(validate(case.sql))
                answer = await catalog.ask(case.question)
            except Exception as error:
                # Solo el tipo: el mensaje puede traer datos de la conexión o de la clave.
                return CaseResult(case=case, failure=type(error).__name__)
        last = answer.attempts[-1].sql
        # Agotar los intentos es un fallo del modelo: cuenta como no acertado, no como «sin medir».
        return CaseResult(case=case, sql=last, hit=answer.result is not None and matches(reference, answer.result))

    return await asyncio.gather(*(run(case) for case in cases))
