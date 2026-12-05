import asyncio
from collections.abc import Sequence

import pytest

from app.assistant.classifier.evaluation.models import EvalCase
from app.assistant.classifier.evaluation.service import MAX_CONCURRENT_CALLS, evaluate
from app.assistant.intent import Intent

from .fakes import CASES, ScriptedClassifier, answers

pytestmark = pytest.mark.anyio


async def test_counts_hits_mistakes_and_failures_in_order():
    result = await evaluate(ScriptedClassifier(answers()), CASES)
    assert [item.case.phrase for item in result.results] == ["acierta", "yerra", "falla"]
    assert (result.hits, result.total) == (1, 3)
    assert [item.case.phrase for item in result.mistakes] == ["yerra"]
    assert [item.failure for item in result.failures] == ["TimeoutError"]
    assert result.for_intent(Intent.CONTACT).hits == 0


async def test_never_runs_more_calls_than_the_limit():
    running = peak = 0

    class Slow(ScriptedClassifier):
        async def classify(self, message: str, history: Sequence[str] = ()) -> Intent:
            nonlocal running, peak
            running += 1
            peak = max(peak, running)
            await asyncio.sleep(0.01)
            running -= 1
            return Intent.DATA_QUERY

    cases = [EvalCase(phrase=str(n), expected=Intent.DATA_QUERY) for n in range(12)]
    assert (await evaluate(Slow({}), cases)).hits == 12
    assert peak == MAX_CONCURRENT_CALLS
