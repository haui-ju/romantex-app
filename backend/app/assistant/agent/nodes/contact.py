from langchain_core.messages import AIMessage
from langgraph.config import get_stream_writer

from ...contact import ContactService
from ...progress import Progress
from ..state import AgentState


class ContactNode:
    """El camino de contacto: arma el botón de WhatsApp con la consulta resumida y responde un texto fijo.

    No usa tools ni redacta la respuesta: el botón sale por el flujo y el texto es de la política.
    """

    def __init__(self, contact: ContactService, reply: str, status_label: str) -> None:
        self._contact = contact
        self._reply = reply
        self._status_label = status_label

    async def __call__(self, state: AgentState) -> dict:
        writer = get_stream_writer()
        writer(Progress(label=self._status_label))
        # Con memoria (B23) hay mensajes anteriores; el resumen usa solo el último, lo que el cliente acaba de pedir.
        writer(await self._contact.link_for(str(state["messages"][-1].content)))
        return {"messages": [AIMessage(self._reply)]}
