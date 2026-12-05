"""La fila de chat.ejecuciones y las métricas EMF de cada respuesta, con modelos y almacenes falsos."""

import logging

import pytest
from langchain_core.messages import AIMessage

from app.api.chat.service import ChatService
from app.api.executions import Execution
from app.assistant.agent.graph import build_graph
from app.assistant.behavior import ModelPrice
from app.assistant.classifier.service import Classifier
from app.assistant.contact import ContactLink
from app.assistant.intent import Intent
from app.assistant.moderation import ModerationService
from app.assistant.sql.errors import SqlExecutionError
from app.assistant.sql.models import QueryResult

from ...assistant.catalog.fakes import GOOD_SQL
from ...assistant.catalog.fakes import service as catalog_service
from ...assistant.classifier.fakes import StructuredFakeModel
from ...support.behavior import behavior, messages
from ...support.products import service as products_service
from ...support.products import variant
from ...support.tool_model import asks, broken, model, says

pytestmark = pytest.mark.anyio

PRICING = {"luna": ModelPrice(input_per_million=2, output_per_million=8)}


def with_id(item, card_id: int):
    """`variant` deja siempre id=1; las tarjetas reales tienen un id distinto por variante."""
    return item.model_copy(update={"card": item.card.model_copy(update={"id": card_id})})


PRODUCTS = products_service(with_id(variant("A", "Lino", "Rojo"), 11), with_id(variant("B", "Drill", "Azul"), 22))


def metered(text: str, input_tokens: int = 1000, output_tokens: int = 500, name: str = "luna") -> AIMessage:
    """Una respuesta que reporta tokens y modelo, como la de un proveedor real."""
    return AIMessage(
        text,
        response_metadata={"model_name": name},
        usage_metadata={
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
        },
    )


class Store:
    """Historial en memoria que devuelve ids crecientes, como la base."""

    def __init__(self) -> None:
        self.saved: list[tuple[int, str]] = []

    async def save(self, role: str, parts: list[dict]) -> int:
        self.saved.append((len(self.saved) + 1, role))
        return len(self.saved)


class Executions:
    """Guarda en memoria las filas de ejecución, o falla si se le indica."""

    def __init__(self, fail: Exception | None = None) -> None:
        self.rows: list[tuple[int, Execution]] = []
        self.fail = fail

    async def __call__(self, message_id: int, execution: Execution) -> None:
        if self.fail:
            raise self.fail
        self.rows.append((message_id, execution))


class FixedContact:
    async def link_for(self, message: str) -> ContactLink:
        return ContactLink(label="Hablar con un asesor", url="https://wa.me/519?text=hola", reason="Cotización")


def classifier(intent: str) -> Classifier:
    return Classifier(StructuredFakeModel(reply={"intent": intent}), "prompt")


async def run(graph, executions: Executions, store: Store | None = None) -> list[str]:
    chat = ChatService(graph, messages().model_error, store or Store(), executions, PRICING)
    return [event async for event in chat.stream_events("hola")]


def emf_records(caplog) -> list[dict]:
    return [record.emf for record in caplog.records if hasattr(record, "emf")]  # type: ignore[attr-defined]


async def test_a_query_with_cards_saves_one_row_linked_to_the_assistant_message(caplog):
    executions, store = Executions(), Store()
    graph = build_graph(
        classifier("consulta"),
        model(asks("show_product_cards", skus=["A", "B", "A"]), metered("Mira estas.")),
        behavior(),
        products=PRODUCTS,
    )
    with caplog.at_level(logging.INFO, logger="app.metrics"):
        await run(graph, executions, store)
    ((message_id, row),) = executions.rows
    assert message_id == 2  # el id del mensaje del asistente, no el del cliente
    assert (row.intencion, row.telas_mostradas, row.derivo_whatsapp, row.desde_cache) == (
        Intent.DATA_QUERY,
        [11, 22],
        False,
        False,
    )
    assert (row.modelo_respuesta, row.tokens_entrada, row.tokens_salida) == ("luna", 1000, 500)
    assert str(row.costo_usd) == "0.006000"
    assert row.ms_primer_evento is not None and row.ms_primer_evento <= row.ms_total
    (emf,) = emf_records(caplog)
    assert emf["Intent"] == "consulta" and emf["Errors"] == 0 and emf["InputTokens"] == 1000


async def test_the_contact_button_is_a_whatsapp_referral():
    executions = Executions()
    graph = build_graph(classifier("contacto"), model(says("x")), behavior(), contact=FixedContact())  # type: ignore[arg-type]
    await run(graph, executions)
    ((_, row),) = executions.rows
    assert row.intencion is Intent.CONTACT and row.derivo_whatsapp is True and row.telas_mostradas == []


async def test_a_message_rejected_by_moderation_counts_as_off_topic_without_sql_or_cards():
    async def flagged(text: str) -> bool:
        return True

    executions = Executions()
    graph = build_graph(classifier("consulta"), model(says("x")), behavior(), moderation=ModerationService(flagged))
    await run(graph, executions)
    ((_, row),) = executions.rows
    assert row.intencion is Intent.OFF_TOPIC and row.sql_generado is None and row.telas_mostradas == []
    assert row.tokens_entrada is None and row.costo_usd is None and row.ms_total >= 0


async def test_the_sql_corrected_on_the_second_attempt_is_saved_with_one_retry():
    catalog = catalog_service(
        GOOD_SQL, GOOD_SQL, outcomes=[SqlExecutionError("mal"), QueryResult(columns=["tela"], rows=[["Lino"]])]
    )[0]
    executions = Executions()
    answer = model(asks("query_catalog", question="¿Qué telas hay?"), metered("Hay Lino."))
    await run(build_graph(classifier("consulta"), answer, behavior(), catalog), executions)
    ((_, row),) = executions.rows
    assert (row.sql_generado, row.sql_ok, row.reintentos) == (GOOD_SQL, True, 1)


async def test_a_failing_executions_store_never_breaks_the_chat_nor_logs_secrets(caplog):
    executions = Executions(fail=ConnectionError("postgresql://app:clave-secreta@host/base"))
    graph = build_graph(classifier("consulta"), model(says("Hola")), behavior())
    with caplog.at_level(logging.WARNING, logger="app.chat"):
        events = await run(graph, executions)
    assert '"finishReason":"stop"' in events[-2].replace(" ", "")
    assert "ConnectionError" in caplog.text and "clave-secreta" not in caplog.text


async def test_a_failed_response_saves_a_row_with_the_type_of_the_error(caplog):
    executions, store = Executions(), Store()
    with caplog.at_level(logging.INFO, logger="app"):
        await run(failing_graph(), executions, store)
    ((message_id, row),) = executions.rows
    assert (message_id, row.intencion, row.error) == (2, Intent.DATA_QUERY, "ConnectionError")
    assert row.telas_mostradas == [] and row.ms_total >= 0
    (emf,) = emf_records(caplog)
    assert emf["Errors"] == 1 and emf["Intent"] == "consulta"
    assert "después del paso tools (ConnectionError)" in caplog.text


async def test_a_failure_before_classifying_saves_the_history_but_no_row():
    executions, store = Executions(), Store()
    await run(build_graph(classifier("detalle-interno"), model(says("x")), behavior()), executions, store)
    assert executions.rows == [] and [role for _, role in store.saved] == ["user", "assistant"]


async def test_every_step_is_logged_without_the_text_of_the_client_or_the_tools(caplog):
    graph = build_graph(classifier("consulta"), model(asks("meters_to_yards", meters=10), says("Listo")), behavior())
    with caplog.at_level(logging.INFO, logger="app"):
        await run(graph, Executions())
    steps = [r.getMessage().split(" (+")[0] for r in caplog.records if r.name == "app.trace"]
    assert steps == ["paso classify", "paso data_query", "paso tools", "paso data_query"]
    text = "\n".join(r.getMessage() for r in caplog.records if r.name in ("app.trace", "app.agent"))
    assert "pide meters_to_yards" in text and "meters_to_yards success" in text and "redacta 5 caracteres" in text
    assert "rondas de datos 1/3, totales 1/6" in text
    assert "hola" not in text and "10.94" not in text


async def test_without_an_executions_store_the_chat_works_and_still_writes_the_metrics(caplog):
    graph = build_graph(classifier("consulta"), model(says("Hola")), behavior())
    chat = ChatService(graph, messages().model_error, Store())
    with caplog.at_level(logging.INFO, logger="app.metrics"):
        events = [event async for event in chat.stream_events("hola")]
    assert events[-1] == "data: [DONE]\n\n" and len(emf_records(caplog)) == 1


async def test_repeating_a_question_marks_the_second_row_as_from_the_cache():
    from app.assistant.cache import TtlCache

    cached = catalog_service(cache=TtlCache(ttl_seconds=3600, max_entries=10))[0]
    ask = asks("query_catalog", question="¿Qué telas hay?")
    executions = Executions()
    graph = build_graph(
        classifier("consulta"), model(ask, metered("Hay Lino."), ask, metered("Hay Lino.")), behavior(), cached
    )
    await run(graph, executions)
    await run(graph, executions)
    assert [row.desde_cache for _, row in executions.rows] == [False, True]


def failing_graph():
    endless = broken(asks("show_product_cards", skus=["A"]))
    return build_graph(classifier("consulta"), endless, behavior(), products=PRODUCTS)


async def test_a_failed_response_offers_the_whatsapp_button_built_from_the_clients_message():
    import json

    from app.assistant.contact import ContactLink

    def fallback(message: str) -> ContactLink:
        return ContactLink(label="Hablar con un asesor", url=f"https://wa.me/519?text={message}", reason="Consulta")

    executions, store = Executions(), Store()
    chat = ChatService(failing_graph(), messages().model_error, store, executions, PRICING, fallback)
    events = [json.loads(e.removeprefix("data: ")) for e in [e async for e in chat.stream_events("hola")][:-1]]
    types = [event["type"] for event in events]
    assert types[-4:] == ["error", "data-contact", "finish-step", "finish"] and events[-1]["finishReason"] == "error"
    assert events[-3]["data"]["url"] == "https://wa.me/519?text=hola"
    # La respuesta fallida se guarda; el botón de emergencia es solo de este flujo.
    assert [role for _, role in store.saved] == ["user", "assistant"] and not executions.rows[0][1].derivo_whatsapp


async def test_without_a_fallback_a_failed_response_ends_with_only_the_error():
    import json

    chat = ChatService(failing_graph(), messages().model_error, Store(), Executions(), PRICING)
    events = [json.loads(e.removeprefix("data: ")) for e in [e async for e in chat.stream_events("hola")][:-1]]
    assert "data-contact" not in {event["type"] for event in events}
