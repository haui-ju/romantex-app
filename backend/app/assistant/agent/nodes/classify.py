from typing import Protocol

from langgraph.config import get_stream_writer

from ...intent import Intent
from ...progress import Progress
from ..state import AgentState


class IntentClassifier(Protocol):
    async def classify(self, message: str) -> Intent: ...


class ClassifyNode:
    """Primer paso del grafo: avisa el avance y anota la intención que decide el camino."""

    def __init__(self, classifier: IntentClassifier, status_label: str) -> None:
        self._classifier = classifier
        self._status_label = status_label

    async def __call__(self, state: AgentState) -> dict:
        # El aviso sale antes de llamar al modelo: el cliente ve avance mientras espera.
        get_stream_writer()(Progress(label=self._status_label))
        return {"intent": await self._classifier.classify(state["messages"][-1].text)}
