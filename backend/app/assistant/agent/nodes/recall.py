import logging

from ...memory import PreferenceStore
from ..state import AgentState

logger = logging.getLogger("app.agent")


class RecallNode:
    """Antes de consultar o recomendar: trae del Store lo que el cliente dijo de sí mismo, una vez por mensaje."""

    def __init__(self, store: PreferenceStore) -> None:
        self._store = store

    async def __call__(self, state: AgentState) -> dict:
        try:
            return {"preferences": await self._store.load(state["messages"][-1].text)}
        except Exception as error:
            # Recordar es un extra: sin memoria se responde igual. Solo el tipo: el detalle puede traer datos.
            logger.warning("no se pudieron leer las preferencias (%s)", type(error).__name__)
            return {"preferences": []}
