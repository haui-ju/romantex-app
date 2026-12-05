from collections.abc import Sequence
from typing import Protocol

from langgraph.config import get_stream_writer

from ...intent import Intent
from ...progress import Progress
from ..state import AgentState

# Cuántos mensajes anteriores ve el clasificador y cuánto de cada uno: solo hace falta entender referencias.
HISTORY_MESSAGES = 4
HISTORY_CHARS = 300
SPEAKERS = {"human": "Cliente", "ai": "Asistente"}


class IntentClassifier(Protocol):
    async def classify(self, message: str, history: Sequence[str] = ()) -> Intent: ...


class ClassifyNode:
    """Primer paso del grafo: avisa el avance y anota la intención que decide el camino."""

    def __init__(self, classifier: IntentClassifier, status_label: str) -> None:
        self._classifier = classifier
        self._status_label = status_label

    async def __call__(self, state: AgentState) -> dict:
        # El aviso sale antes de llamar al modelo: el cliente ve avance mientras espera.
        get_stream_writer()(Progress(label=self._status_label))
        *before, last = state["messages"]
        return {"intent": await self._classifier.classify(last.text, _history(before))}


def _history(messages: list) -> list[str]:
    """Los últimos mensajes con texto del cliente y del asistente; las tools y los textos vacíos no cuentan."""
    spoken = [(SPEAKERS[m.type], m.text) for m in messages if m.type in SPEAKERS and m.text]
    return [f"{who}: {text[:HISTORY_CHARS]}" for who, text in spoken[-HISTORY_MESSAGES:]]
