import logging
from collections.abc import AsyncIterator
from typing import Any, cast

from langchain_core.messages import AIMessageChunk, HumanMessage
from langgraph.graph.state import CompiledStateGraph

from ...assistant.agent.graph import ANSWER_NODE
from .sse import DONE, error_event, text_event

logger = logging.getLogger("app.chat")


class ChatService:
    """Ejecuta el agente con un mensaje y entrega la respuesta como eventos SSE."""

    def __init__(self, agent: CompiledStateGraph, model_error_message: str) -> None:
        self._agent = agent
        # Texto genérico de policy.yaml: el detalle del proveedor va al log, no al cliente.
        self._model_error_message = model_error_message

    async def _chunks(self, message: str) -> AsyncIterator[str]:
        stream = self._agent.astream({"messages": [HumanMessage(message)]}, stream_mode="messages")
        # En modo "messages" cada elemento es la tupla (trozo, metadatos); LangGraph la tipa como unión de modos.
        async for item in stream:
            chunk, metadata = cast(tuple[Any, dict[str, Any]], item)
            # Solo el texto del nodo que redacta; otros nodos futuros no deben mezclarse con la respuesta.
            if metadata["langgraph_node"] == ANSWER_NODE and isinstance(chunk, AIMessageChunk) and chunk.text:
                yield chunk.text

    async def stream_events(self, message: str) -> AsyncIterator[str]:
        try:
            async for text in self._chunks(message):
                yield text_event(text)
        except Exception:
            # El estado HTTP ya es 200: el fallo se avisa dentro del flujo y el detalle queda en el log.
            logger.exception("falló el modelo al generar la respuesta")
            yield error_event(self._model_error_message)
        yield DONE
