import asyncio
import logging
import time
from collections.abc import AsyncIterator, Callable, Mapping
from decimal import Decimal
from typing import Any, Literal, NamedTuple, Protocol, cast
from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph.state import CompiledStateGraph
from pydantic import BaseModel

from ...assistant.agent import MODERATED_NODE, REPLY_NODES, TOOL_NODES
from ...assistant.behavior import ModelPrice
from ...assistant.contact import ContactLink
from ...assistant.products import Comparison, ProductCard
from ...assistant.progress import Progress
from ...assistant.telemetry import RunRecorder, UsageCallback, current_recorder
from ...assistant.tools import INTERFACE_TOOLS, ActionButton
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
from ..executions import Execution, SaveExecution, build_execution, emit_metrics
from .trace import Trace

logger = logging.getLogger("app.chat")

MAX_BUTTONS = 3
# Un único historial por ahora: el hilo de la memoria es la conversación 1 (B24 la reutiliza).
THREAD_CONFIG: RunnableConfig = {"configurable": {"thread_id": "1"}}
# Lo que una tool deja para el cliente además del texto: botones, tarjetas o una tabla.
Artifact = list[ActionButton] | list[ProductCard] | Comparison
# Los nodos cuyo texto ve el cliente: los caminos de respuesta y el rechazo por moderación.
STREAMED_NODES = {*REPLY_NODES.values(), MODERATED_NODE}
# La dimensión de las métricas cuando la respuesta falló antes de que hablara algún camino.
UNCLASSIFIED = "sin_clasificar"


class Spoken(NamedTuple):
    """Un trozo de texto de la respuesta y el nodo del grafo que lo escribió."""

    node: str
    text: str


def _unique_cards(cards: list[ProductCard]) -> list[ProductCard]:
    """Sin repetir por SKU: el modelo puede pedir la misma tarjeta en dos rondas."""
    return list({card.sku: card for card in cards}.values())


def _cards_part(cards: list[ProductCard]) -> ProductCardsPart:
    unique = _unique_cards(cards)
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

    async def save(self, role: str, parts: list[dict[str, Any]]) -> int | None: ...


class ChatService:
    """Ejecuta el agente con un mensaje y entrega la respuesta como eventos SSE; si hay almacén, guarda lo hablado."""

    def __init__(
        self,
        agent: CompiledStateGraph,
        model_error_message: str,
        history: MessageStore | None = None,
        executions: SaveExecution | None = None,
        pricing: Mapping[str, ModelPrice] | None = None,
        contact_fallback: Callable[[str], ContactLink] | None = None,
        turn: asyncio.Lock | None = None,
    ) -> None:
        self._agent = agent
        # Hay una sola conversación: dos turnos a la vez mezclarían sus pedidos de tools en la memoria.
        self._turn = turn or asyncio.Lock()
        self._history = history
        self._executions = executions
        self._pricing = pricing or {}
        # El botón de WhatsApp sin modelo: la salida del cliente cuando la respuesta falla.
        self._contact_fallback = contact_fallback
        # Texto genérico de policy.yaml: el detalle del proveedor va al log, no al cliente.
        self._model_error_message = model_error_message

    async def _run(
        self, message: str, recorder: RunRecorder, trace: Trace
    ) -> AsyncIterator[Progress | ContactLink | Spoken | Artifact]:
        """Avisos de avance, trozos de la respuesta y botones pedidos, en el orden en que salen del grafo."""
        # El callback va en el config: LangGraph lo propaga a todas las llamadas a modelos de la petición.
        config: RunnableConfig = {**THREAD_CONFIG, "callbacks": [UsageCallback(recorder)]}
        stream = self._agent.astream(
            {"messages": [HumanMessage(message)]}, config, stream_mode=["custom", "messages", "updates"]
        )
        # LangGraph tipa cada elemento como unión de modos: con una lista de modos es la tupla (modo, contenido).
        async for item in stream:
            mode, payload = cast(tuple[str, Any], item)
            if mode == "updates":
                trace.record(payload)
                continue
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
                yield Spoken(metadata["langgraph_node"], chunk.text)

    async def _save(self, role: str, parts: list[BaseModel]) -> int | None:
        """Guarda un mensaje en el historial y devuelve su id. Si falla, el chat sigue: solo se registra el tipo."""
        if self._history is None or not parts:
            return None
        try:
            return await self._history.save(
                role, [part.model_dump(mode="json", by_alias=True, exclude_none=True) for part in parts]
            )
        except Exception as error:
            # Sin traza ni texto del error: podrían traer el mensaje del cliente o datos de la conexión.
            logger.warning("no se pudo guardar el mensaje en el historial (%s)", type(error).__name__)
            return None

    async def _save_execution(self, message_id: int | None, execution: Execution) -> None:
        """Guarda la fila de ejecución enlazada al mensaje del asistente; nunca rompe el chat."""
        if self._executions is None or message_id is None:
            return
        try:
            await self._executions(message_id, execution)
        except Exception as error:
            logger.warning("no se pudo guardar la ejecución (%s)", type(error).__name__)

    async def stream_events(self, message: str) -> AsyncIterator[str]:
        """La respuesta como eventos SSE; espera su turno si todavía se está respondiendo otro mensaje."""
        async with self._turn:
            async for event in self._answer(message):
                yield event

    async def _answer(self, message: str) -> AsyncIterator[str]:
        started = time.perf_counter()
        recorder = RunRecorder()
        trace = Trace(started)
        current_recorder.set(recorder)  # la tool de consulta anota ahí su SQL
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
        reply_node: str | None = None
        first_text_ms: int | None = None
        try:
            async for item in self._run(message, recorder, trace):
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
                    first_text_ms = _elapsed_ms(started)
                reply_node = reply_node or item.node
                written.append(item.text)
                yield to_sse(TextDeltaEvent(id=text_id, delta=item.text))
        except (asyncio.CancelledError, GeneratorExit):
            logger.warning("el cliente cortó la respuesta después del paso %s", trace.last_step)
            raise
        except Exception as error:
            # El estado HTTP ya es 200: el fallo se avisa dentro del flujo y el detalle queda en el log.
            logger.exception("falló el agente después del paso %s (%s)", trace.last_step, type(error).__name__)
            if text_open:
                yield to_sse(TextEndEvent(id=text_id))
            yield to_sse(ErrorEvent(error_text=self._model_error_message))
            if self._contact_fallback is not None:
                # No se guarda en el historial: es solo de este flujo en vivo.
                link = self._contact_fallback(message)
                yield to_sse(ContactPart(data=ContactData(etiqueta=link.label, url=link.url, motivo=link.reason)))
            reason: Literal["stop", "error"] = "error"
            await self._record_failure(
                error, trace, recorder, written, reply_node, first_text_ms, total_ms=_elapsed_ms(started)
            )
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
            # El cliente ya recibió todo: guardar y medir no lo hace esperar más de lo que ya esperó.
            total_ms = _elapsed_ms(started)
            message_id = await self._save(
                "assistant", [*([TextPart(text="".join(written))] if written else []), *extras]
            )
            execution = build_execution(
                reply_node=reply_node,
                recorder=recorder,
                card_ids=[card.id for card in _unique_cards(cards)],
                contacted=contact is not None,
                first_text_ms=first_text_ms,
                total_ms=total_ms,
                pricing=self._pricing,
            )
            await self._save_execution(message_id, execution)
            self._emit(
                execution.intencion.value, recorder, total_ms=total_ms, first_text_ms=first_text_ms, error=False,
                cost=execution.costo_usd,
            )  # fmt: skip
            reason = "stop"
        yield to_sse(FinishStepEvent())
        yield to_sse(FinishEvent(finish_reason=reason))
        yield DONE
        current_recorder.set(None)

    async def _record_failure(
        self,
        error: Exception,
        trace: Trace,
        recorder: RunRecorder,
        written: list[str],
        reply_node: str | None,
        first_text_ms: int | None,
        *,
        total_ms: int,
    ) -> None:
        """Guarda lo que el cliente vio y la fila con el tipo del error; sin intención solo hay historial y métricas."""
        texts = ["".join(written), self._model_error_message]
        message_id = await self._save("assistant", [TextPart(text=text) for text in texts if text])
        execution = None
        if trace.intent is not None:
            execution = build_execution(
                intent=trace.intent,
                reply_node=reply_node,
                recorder=recorder,
                card_ids=[],
                contacted=False,
                first_text_ms=first_text_ms,
                total_ms=total_ms,
                pricing=self._pricing,
                error=type(error).__name__,
            )
            await self._save_execution(message_id, execution)
        self._emit(
            UNCLASSIFIED if trace.intent is None else trace.intent.value,
            recorder,
            total_ms=total_ms,
            first_text_ms=first_text_ms,
            error=True,
            cost=execution.costo_usd if execution else None,
        )

    def _emit(
        self,
        intent: str,
        recorder: RunRecorder,
        *,
        total_ms: int,
        first_text_ms: int | None,
        error: bool,
        cost: Decimal | None = None,
    ) -> None:
        emit_metrics(
            intent=intent,
            total_ms=total_ms,
            first_text_ms=first_text_ms,
            input_tokens=recorder.input_tokens,
            output_tokens=recorder.output_tokens,
            cost_usd=float(cost) if cost is not None else None,
            error=error,
        )


def _elapsed_ms(started: float) -> int:
    return round((time.perf_counter() - started) * 1000)
