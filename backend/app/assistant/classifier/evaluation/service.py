import asyncio

from ..service import Classifier
from .models import CaseResult, EvalCase, EvaluationResult

# Bastante más rápido que una por una, sin acercarse a los límites de la cuenta de OpenAI.
MAX_CONCURRENT_CALLS = 4


async def evaluate(classifier: Classifier, cases: list[EvalCase]) -> EvaluationResult:
    """Clasifica todas las frases; el resultado conserva su orden."""
    slots = asyncio.Semaphore(MAX_CONCURRENT_CALLS)

    async def run(case: EvalCase) -> CaseResult:
        async with slots:
            try:
                return CaseResult(case=case, obtained=await classifier.classify(case.phrase))
            except Exception as error:
                # Un fallo no corta la corrida. Solo el tipo: el mensaje puede traer parte de la clave.
                return CaseResult(case=case, failure=type(error).__name__)

    return EvaluationResult(results=await asyncio.gather(*(run(case) for case in cases)))
