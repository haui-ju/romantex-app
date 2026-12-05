from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import Runnable

from .models import ContactSummary

NO_STREAM_TAG = "nostream"


class ContactSummarizer:
    """Resume la consulta del cliente en un motivo y un mensaje para el asesor, con salida estructurada."""

    def __init__(self, model: BaseChatModel, system_prompt: str) -> None:
        self._model = model
        self._system_prompt = system_prompt

    def chain(self) -> Runnable:
        """El modelo con salida estructurada, marcado para que LangGraph no transmita su JSON como respuesta."""
        # Se enlaza aquí y no al construir: un modelo sin salida estructurada (el falso) no debe impedir arrancar.
        return self._model.with_structured_output(ContactSummary, method="function_calling").with_config(
            tags=[NO_STREAM_TAG]
        )

    async def summarize(self, message: str) -> ContactSummary:
        result = await self.chain().ainvoke([SystemMessage(self._system_prompt), HumanMessage(message)])
        return ContactSummary.model_validate(result)
