"""Una línea de log por cada paso del grafo, sin texto del cliente ni argumentos o contenidos de las tools."""

import logging
import time
from collections.abc import Mapping
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, ToolMessage

from ...assistant.agent import MODERATED_NODE
from ...assistant.intent import Intent

logger = logging.getLogger("app.trace")

# El nombre de una tool lo escribe el modelo: se recorta por si inventa uno.
NAME_CHARS = 60


class Trace:
    """Sigue una respuesta paso a paso y recuerda la intención y el último paso, para explicar un fallo."""

    def __init__(self, started: float) -> None:
        self._started = started
        self.intent: Intent | None = None
        self.last_step = "inicio"

    def record(self, update: Mapping[str, Any]) -> None:
        """`update` es lo que entrega el modo `updates` de LangGraph: el nodo que terminó y lo que cambió."""
        for node, changes in update.items():
            changes = changes or {}
            if "intent" in changes:
                self.intent = changes["intent"]
            if node == MODERATED_NODE:
                self.intent = Intent.OFF_TOPIC
            self.last_step = node
            elapsed_ms = round((time.perf_counter() - self._started) * 1000)
            logger.info("paso %s (+%d ms): %s", node, elapsed_ms, _describe(changes))


def _describe(changes: Mapping[str, Any]) -> str:
    facts = []
    if "flagged" in changes:
        facts.append(f"rechazado por moderación: {'sí' if changes['flagged'] else 'no'}")
    if "intent" in changes:
        facts.append(f"intención {changes['intent'].value}")
    if "preferences" in changes:
        facts.append(f"preferencias guardadas: {len(changes['preferences'])}")
    facts.extend(filter(None, (_message(message) for message in changes.get("messages", []))))
    return "; ".join(facts) or "sin cambios"


def _message(message: BaseMessage) -> str | None:
    if isinstance(message, ToolMessage):
        return f"{str(message.name)[:NAME_CHARS]} {message.status} ({len(message.text)} caracteres)"
    if not isinstance(message, AIMessage):
        return None
    if message.tool_calls:
        return "pide " + ", ".join(call["name"][:NAME_CHARS] for call in message.tool_calls)
    return f"redacta {len(message.text)} caracteres"
