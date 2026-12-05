"""El historial tal como el proveedor lo acepta: cada pedido de tools seguido de todos sus resultados."""

from collections.abc import Sequence

from langchain_core.messages import AIMessage, BaseMessage, ToolMessage


def well_formed(messages: Sequence[BaseMessage]) -> list[BaseMessage]:
    """Quita los pedidos que quedaron sin resultado (respuesta cortada, servidor reiniciado) y los resultados sueltos.

    Un solo pedido sin resultado hace que el proveedor rechace todas las llamadas siguientes de la conversación.
    """
    clean: list[BaseMessage] = []
    index = 0
    while index < len(messages):
        message = messages[index]
        index += 1
        if isinstance(message, ToolMessage):
            continue
        if not (isinstance(message, AIMessage) and message.tool_calls):
            clean.append(message)
            continue
        results: list[ToolMessage] = []
        while index < len(messages) and isinstance(result := messages[index], ToolMessage):
            results.append(result)
            index += 1
        if {call["id"] for call in message.tool_calls} <= {result.tool_call_id for result in results}:
            clean.extend([message, *results])
    return clean
