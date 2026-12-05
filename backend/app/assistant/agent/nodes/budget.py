"""Qué tools puede pedir todavía el modelo en el mensaje que está respondiendo."""

from collections.abc import Sequence
from typing import NamedTuple

from langchain_core.messages import AIMessage, BaseMessage, ToolMessage
from langchain_core.tools import BaseTool

from ...tools import INTERFACE_TOOLS

MAX_DATA_ROUNDS = 3
# Las rondas de datos más una por cada tool de presentación.
MAX_ROUNDS = MAX_DATA_ROUNDS + len(INTERFACE_TOOLS)


class Usage(NamedTuple):
    rounds: int
    data_rounds: int
    # Tools de presentación que ya mostraron algo.
    shown: frozenset[str]


def turn_usage(turn: Sequence[BaseMessage]) -> Usage:
    """Lo gastado en `turn`: los mensajes desde el último del cliente."""
    requests = [message.tool_calls for message in turn if isinstance(message, AIMessage) and message.tool_calls]
    data_rounds = sum(any(call["name"] not in INTERFACE_TOOLS for call in calls) for calls in requests)
    shown = frozenset(
        message.name
        for message in turn
        # Sin artefacto no se mostró nada (skus que no existen, base caída): puede volver a intentarlo.
        if isinstance(message, ToolMessage) and message.name in INTERFACE_TOOLS and message.artifact
    )
    return Usage(len(requests), data_rounds, shown)


def available_tools(tools: Sequence[BaseTool], usage: Usage) -> list[BaseTool]:
    """Las de datos mientras quede cupo; cada una de presentación hasta que muestre; ninguna al llegar al total."""
    if usage.rounds >= MAX_ROUNDS:
        return []
    return [
        tool
        for tool in tools
        if (tool.name not in usage.shown if tool.name in INTERFACE_TOOLS else usage.data_rounds < MAX_DATA_ROUNDS)
    ]
