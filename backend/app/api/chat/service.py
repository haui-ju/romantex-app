import logging
from collections.abc import AsyncIterator
from typing import Any, Literal, cast
from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.graph.state import CompiledStateGraph

from ...assistant.agent.graph import REPLY_NODES, TOOLS_NODE
from ...assistant.agent.progress import Progress
from ...assistant.tools.actions import SHOW_ACTIONS, ActionButton
from ..contract.events import (
    DONE,
    ErrorEvent,
    FinishEvent,
    FinishStepEvent,
    StartEvent,
    StartStepEvent,
    TextDeltaEvent,
    TextEndEvent,
    TextStartEvent,
    to_sse,
)
from ..contract.parts import ActionsData, ActionsPart, Button, StatusData, StatusPart

logger = logging.getLogger("app.chat")

MAX_BUTTONS = 3


def _actions_part(buttons: list[ActionButton]) -> ActionsPart:
    # El modelo puede pedir el mismo botón en dos rondas: sin repetidos y en el orden pedido.
    unique = list(dict.fromkeys(buttons))[:MAX_BUTTONS]
    return ActionsPart(data=ActionsData(botones=[Button(etiqueta=b.label, prompt=b.prompt) for b in unique]))


class ChatService:
    """Ejecuta el agente con un mensaje y entrega la respuesta como eventos SSE."""

    def __init__(self, agent: CompiledStateGraph, model_error_message: str) -> None:
        self._agent = agent
        # Texto genérico de policy.yaml: el detalle del proveedor va al log, no al cliente.
        self._model_error_message = model_error_message

    async def _run(self, message: str) -> AsyncIterator[Progress | str | list[ActionButton]]:
        """Avisos de avance, trozos de la respuesta y botones pedidos, en el orden en que salen del grafo."""
        stream = self._agent.astream({"messages": [HumanMessage(message)]}, stream_mode=["custom", "messages"])
        # LangGraph tipa cada elemento como unión de modos: con una lista de modos es la tupla (modo, contenido).
        async for item in stream:
            mode, payload = cast(tuple[str, Any], item)
            if mode == "custom":
                yield payload
                continue
            chunk, metadata = payload
            if metadata["langgraph_node"] == TOOLS_NODE:
                # De las tools solo salen los botones armados; su texto es para el modelo.
                if isinstance(chunk, ToolMessage) and chunk.name == SHOW_ACTIONS and chunk.artifact:
                    yield chunk.artifact
                continue
            # Solo lo que responde un camino: la llamada del clasificador no se mezcla con la respuesta.
            if metadata["langgraph_node"] in REPLY_NODES.values() and isinstance(chunk, AIMessage) and chunk.text:
                yield chunk.text

    async def stream_events(self, message: str) -> AsyncIterator[str]:
        yield to_sse(StartEvent(message_id=f"msg_{uuid4().hex}"))
        yield to_sse(StartStepEvent())
        text_id = f"txt_{uuid4().hex[:8]}"
        text_open = False
        buttons: list[ActionButton] = []
        try:
            async for item in self._run(message):
                if isinstance(item, Progress):
                    yield to_sse(StatusPart(data=StatusData(etiqueta=item.label)))
                    continue
                if isinstance(item, list):
                    # Se guardan para el final: los botones van debajo del texto.
                    buttons.extend(item)
                    continue
                if not text_open:
                    yield to_sse(TextStartEvent(id=text_id))
                    text_open = True
                yield to_sse(TextDeltaEvent(id=text_id, delta=item))
        except Exception:
            # El estado HTTP ya es 200: el fallo se avisa dentro del flujo y el detalle queda en el log.
            logger.exception("falló el agente al generar la respuesta")
            if text_open:
                yield to_sse(TextEndEvent(id=text_id))
            yield to_sse(ErrorEvent(error_text=self._model_error_message))
            reason: Literal["stop", "error"] = "error"
        else:
            if text_open:
                yield to_sse(TextEndEvent(id=text_id))
            if buttons:
                yield to_sse(_actions_part(buttons))
            reason = "stop"
        yield to_sse(FinishStepEvent())
        yield to_sse(FinishEvent(finish_reason=reason))
        yield DONE
