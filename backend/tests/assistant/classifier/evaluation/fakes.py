from app.assistant.classifier.evaluation.models import EvalCase
from app.assistant.classifier.models import Intent
from app.assistant.classifier.service import Classifier


class ScriptedClassifier(Classifier):
    """Clasificador sin modelo: responde lo que dice `answers` y falla con lo que sea una excepción."""

    def __init__(self, answers: dict[str, Intent | Exception]) -> None:
        self.answers = answers
        self.asked: list[str] = []

    async def classify(self, message: str) -> Intent:
        self.asked.append(message)
        answer = self.answers[message]
        if isinstance(answer, Exception):
            raise answer
        return answer


CASES = [
    EvalCase(phrase="acierta", expected=Intent.DATA_QUERY),
    EvalCase(phrase="yerra", expected=Intent.CONTACT),
    EvalCase(phrase="falla", expected=Intent.OFF_TOPIC),
]


def answers() -> dict[str, Intent | Exception]:
    return {"acierta": Intent.DATA_QUERY, "yerra": Intent.DATA_QUERY, "falla": TimeoutError("sk-secreta")}
