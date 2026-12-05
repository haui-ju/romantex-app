from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import Runnable

from ...common.settings import ServerSettings
from .models import Preferences, merge_preferences

NO_STREAM_TAG = "nostream"


class PreferenceExtractor:
    """Saca del mensaje del cliente lo que declaró de sí mismo, con salida estructurada."""

    def __init__(self, model: BaseChatModel, system_prompt: str) -> None:
        self._model = model
        self._system_prompt = system_prompt

    def chain(self) -> Runnable:
        """El modelo con salida estructurada, marcado para que LangGraph no transmita su JSON como respuesta."""
        # Se enlaza aquí y no al construir: un modelo sin salida estructurada (el falso) no debe impedir arrancar.
        return self._model.with_structured_output(Preferences, method="function_calling").with_config(
            tags=[NO_STREAM_TAG]
        )

    async def update(self, saved: list[str], message: str) -> list[str]:
        """Las preferencias guardadas más las que el mensaje declara y todavía no estaban."""
        # Lo ya guardado va como datos aparte, para que no vuelva escrito con otras palabras.
        known = (
            [HumanMessage(f"Ya guardado (no lo repitas):\n{chr(10).join(f'- {text}' for text in saved)}")]
            if saved
            else []
        )
        result = await self.chain().ainvoke([SystemMessage(self._system_prompt), *known, HumanMessage(message)])
        return merge_preferences(saved, Preferences.model_validate(result).preferences)


def build_extractor(settings: ServerSettings, model: BaseChatModel, system_prompt: str) -> PreferenceExtractor | None:
    """El extractor de preferencias, o None con FAKE_LLM: el modelo falso no produce salida estructurada."""
    if settings.fake_llm:
        return None
    return PreferenceExtractor(model, system_prompt)
