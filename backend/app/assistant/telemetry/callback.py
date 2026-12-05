from typing import Any
from uuid import UUID

from langchain_core.callbacks import AsyncCallbackHandler
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import LLMResult

from .recorder import RunRecorder

UNKNOWN_MODEL = "desconocido"


class UsageCallback(AsyncCallbackHandler):
    """Suma los tokens de cada llamada a un modelo en el recolector de la petición.

    Se pasa en el `config` de `astream`: LangGraph lo propaga a todas las llamadas de los nodos y las tools
    (clasificador, SQL, extractor de preferencias y respuesta), no solo a la que redacta.
    """

    def __init__(self, recorder: RunRecorder) -> None:
        self._recorder = recorder
        # La llamada empieza y termina en eventos distintos: el nodo se recuerda por `run_id`.
        self._node_by_run: dict[UUID, str] = {}

    async def on_chat_model_start(
        self,
        serialized: dict[str, Any],
        messages: list[list[BaseMessage]],
        *,
        run_id: UUID,
        metadata: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> None:
        node = (metadata or {}).get("langgraph_node")
        if isinstance(node, str):
            self._node_by_run[run_id] = node

    async def on_llm_end(self, response: LLMResult, *, run_id: UUID, **kwargs: Any) -> None:
        node = self._node_by_run.pop(run_id, None)
        generations = response.generations[0] if response.generations else []
        # Solo las llamadas de chat traen `message`; un modelo de texto plano no reporta tokens aquí.
        message = getattr(generations[0], "message", None) if generations else None
        if not isinstance(message, AIMessage):
            return
        model = str(message.response_metadata.get("model_name") or UNKNOWN_MODEL)
        if node is not None:
            self._recorder.model_by_node[node] = model
        if message.usage_metadata:
            self._recorder.add_usage(
                model, message.usage_metadata["input_tokens"], message.usage_metadata["output_tokens"]
            )
