import logging
from collections.abc import AsyncIterator
from typing import Any, Literal, Protocol, cast
from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph.state import CompiledStateGraph
from pydantic import BaseModel

from ...assistant.agent import MODERATED_NODE, REPLY_NODES, TOOL_NODES
from ...assistant.contact import ContactLink
from ...assistant.products import Comparison, ProductCard
from ...assistant.progress import Progress
from ...assistant.tools import SHOW_ACTIONS, SHOW_COMPARISON_TABLE, SHOW_PRODUCT_CARDS, ActionButton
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
from ..contract.parts import (
    ActionsData,
    ActionsPart,
    Button,
    ButtonAction,
    ComparisonRow,
    ComparisonTableData,
    ComparisonTablePart,
    ContactData,
    ContactPart,
    Product,
    ProductCardsData,
    ProductCardsPart,
    StatusData,
    StatusPart,
    TextPart,
)

logger = logging.getLogger("app.chat")

MAX_BUTTONS = 3
# Un único historial por ahora: el hilo de la memoria es la conversación 1 (B24 la reutiliza).
THREAD_CONFIG: RunnableConfig = {"configurable": {"thread_id": "1"}}
# Lo que una tool deja para el cliente además del texto: botones, tarjetas o una tabla.
Artifact = list[ActionButton] | list[ProductCard] | Comparison
INTERFACE_TOOLS = {SHOW_ACTIONS, SHOW_PRODUCT_CARDS, SHOW_COMPARISON_TABLE}
# Los nodos cuyo texto ve el cliente: los caminos de respuesta y el rechazo por moderación.
STREAMED_NODES = {*REPLY_NODES.values(), MODERATED_NODE}


def _cards_part(cards: list[ProductCard]) -> ProductCardsPart:
    unique = list({card.sku: card for card in cards}.values())
    items = [
        Product(
            id=card.id,
            sku=card.sku,
            nombre=card.name,
            color=card.color,
            precio_metro=card.price_per_meter,
            moneda=card.currency,
            imagen_miniatura_url=card.thumbnail_url,
            imagen_url=card.image_url,
        )
        for card in unique
    ]
    return ProductCardsPart(data=ProductCardsData(items=items))


def _table_part(table: Comparison) -> ComparisonTablePart:
    rows = [ComparisonRow(atributo=row.attribute, valores=row.values) for row in table.rows]
    return ComparisonTablePart(data=ComparisonTableData(columnas=table.columns, filas=rows))


def _actions_part(buttons: list[ActionButton]) -> ActionsPart:
    # El modelo puede pedir el mismo botón en dos rondas: sin repetidos y en el orden pedido.
    unique = list(dict.fromkeys(buttons))[:MAX_BUTTONS]
    return ActionsPart(data=ActionsData(botones=[_button(b) for b in unique]))


def _button(button: ActionButton) -> Button:
    if button.action is None:
        return Button(etiqueta=button.label, prompt=button.prompt)
    return Button(etiqueta=button.label, accion=ButtonAction(nombre=button.action, parametros=dict(button.params)))


class MessageStore(Protocol):
    """Donde se guarda lo hablado; lo implementa `conversations` y `main.py` lo conecta."""

    async def save(self, role: str, parts: list[dict[str, Any]]) -> None: ...


class ChatService:
    """Ejecuta el agente con un mensaje y entrega la respuesta como eventos SSE; si hay almacén, guarda lo hablado."""

    def __init__(
        self, agent: CompiledStateGraph, model_error_message: str, history: MessageStore | None = None
    ) -> None:
        self._agent = agent
        self._history = history
        # Texto genérico de policy.yaml: el detalle del proveedor va al log, no al cliente.
        self._model_error_message = model_error_message

    async def _run(self, message: str) -> AsyncIterator[Progress | ContactLink | str | Artifact]:
        """Avisos de avance, trozos de la respuesta y botones pedidos, en el orden en que salen del grafo."""
        stream = self._agent.astream(
            {"messages": [HumanMessage(message)]}, THREAD_CONFIG, stream_mode=["custom", "messages"]
        )
        # LangGraph tipa cada elemento como unión de modos: con una lista de modos es la tupla (modo, contenido).
        async for item in stream:
            mode, payload = cast(tuple[str, Any], item)
            if mode == "custom":
                yield payload
                continue
            chunk, metadata = payload
            if metadata["langgraph_node"] in TOOL_NODES:
                # De las tools solo sale lo que arman para el cliente; su texto es para el modelo.
                if isinstance(chunk, ToolMessage) and chunk.name in INTERFACE_TOOLS and chunk.artifact:
                    yield chunk.artifact
                continue
            # Solo lo que responde un camino: la llamada del clasificador no se mezcla con la respuesta.
            if metadata["langgraph_node"] in STREAMED_NODES and isinstance(chunk, AIMessage) and chunk.text:
                yield chunk.text

    async def _save(self, role: str, parts: list[BaseModel]) -> None:
        """Guarda un mensaje en el historial. Si falla, el chat sigue: solo se registra el tipo de error."""
        if self._history is None or not parts:
            return
        try:
            await self._history.save(
                role, [part.model_dump(mode="json", by_alias=True, exclude_none=True) for part in parts]
            )
        except Exception as error:
            # Sin traza ni texto del error: podrían traer el mensaje del cliente o datos de la conexión.
            logger.warning("no se pudo guardar el mensaje en el historial (%s)", type(error).__name__)

    async def stream_events(self, message: str) -> AsyncIterator[str]:
        await self._save("user", [TextPart(text=message)])
        yield to_sse(StartEvent(message_id=f"msg_{uuid4().hex}"))
        yield to_sse(StartStepEvent())
        text_id = f"txt_{uuid4().hex[:8]}"
        text_open = False
        written: list[str] = []
        buttons: list[ActionButton] = []
        cards: list[ProductCard] = []
        table: Comparison | None = None
        contact: ContactLink | None = None
        try:
            async for item in self._run(message):
                if isinstance(item, Progress):
                    yield to_sse(StatusPart(data=StatusData(etiqueta=item.label)))
                    continue
                if isinstance(item, ContactLink):
                    contact = item  # el nodo de contacto lo emite una sola vez
                    continue
                if isinstance(item, Comparison):
                    table = item  # la última tabla pedida reemplaza a las anteriores
                    continue
                if isinstance(item, list):
                    # Se guardan para el final: tarjetas, tabla y botones van debajo del texto.
                    buttons.extend(entry for entry in item if isinstance(entry, ActionButton))
                    cards.extend(entry for entry in item if isinstance(entry, ProductCard))
                    continue
                if not text_open:
                    yield to_sse(TextStartEvent(id=text_id))
                    text_open = True
                written.append(item)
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
            # Tras el texto (que ya salió en trozos) van las demás partes; todas se guardan en el historial.
            extras: list[BaseModel] = []
            if cards:
                extras.append(_cards_part(cards))
            if table is not None:
                extras.append(_table_part(table))
            if contact is not None:
                extras.append(
                    ContactPart(data=ContactData(etiqueta=contact.label, url=contact.url, motivo=contact.reason))
                )
            if buttons:
                extras.append(_actions_part(buttons))
            for part in extras:
                yield to_sse(part)  # type: ignore[arg-type]
            await self._save("assistant", [*([TextPart(text="".join(written))] if written else []), *extras])
            reason = "stop"
        yield to_sse(FinishStepEvent())
        yield to_sse(FinishEvent(finish_reason=reason))
        yield DONE
