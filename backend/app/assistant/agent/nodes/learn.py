import logging
from typing import Protocol

from ...memory import PreferenceStore
from ..state import AgentState

logger = logging.getLogger("app.agent")


class PreferenceUpdater(Protocol):
    async def update(self, saved: list[str], message: str) -> list[str]: ...


class LearnNode:
    """Último paso de consulta y recomendación: guarda lo que el cliente declaró de sí mismo.

    Con `store` sobrevive a la conversación; sin él queda en el estado del hilo.
    """

    def __init__(self, extractor: PreferenceUpdater, store: PreferenceStore | None = None) -> None:
        self._extractor = extractor
        self._store = store

    async def __call__(self, state: AgentState) -> dict:
        # El mensaje del cliente es el último HumanMessage: tras la respuesta hay mensajes de la IA y de tools.
        human = next(message for message in reversed(state["messages"]) if message.type == "human")
        try:
            preferences = await self._extractor.update(state.get("preferences", []), human.text)
            if self._store is not None:
                await self._store.save(preferences)
        except Exception as error:
            # La respuesta ya salió: aprender es un extra y no debe convertirla en error.
            logger.warning("no se pudieron aprender las preferencias (%s)", type(error).__name__)
            return {}
        return {"preferences": preferences}
