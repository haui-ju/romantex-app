import json
import logging

import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, MessagesState, StateGraph

from app.api.chat.service import ChatService
from app.api.contract.events import DONE
from app.assistant.agent.graph import MAX_TOOL_ROUNDS, REPLY_NODES, build_graph
from app.assistant.behavior.actions import ActionDefinition, ActionParam
from app.assistant.classifier.service import Classifier
from app.assistant.contact import ContactLink
from app.assistant.intent import Intent
from app.assistant.moderation import ModerationService

from ...assistant.catalog.fakes import service as catalog_service
from ...assistant.classifier.fakes import StructuredFakeModel
from ...support.behavior import behavior, messages
from ...support.products import service as products_service
from ...support.products import variant
from ...support.tool_model import asks, model, says

pytestmark = pytest.mark.anyio

POLICY_ERROR = messages().model_error


def _service(reply: object, answer_model=None) -> ChatService:
    """El agente completo, con el clasificador real sobre un modelo falso que responde `reply`."""
    classifier = Classifier(StructuredFakeModel(reply=reply), "prompt")
    return ChatService(build_graph(classifier, answer_model or model(says("x")), behavior()), POLICY_ERROR)


async def _decode(service: ChatService) -> list[dict]:
    """Los eventos JSON, sin el [DONE] final."""
    events = [event async for event in service.stream_events("hola")]
    assert events[-1] == DONE
    return [json.loads(event.removeprefix("data: ")) for event in events[:-1]]


async def test_streams_status_then_the_reply_of_the_chosen_path():
    decoded = await _decode(_service({"intent": "contacto"}))
    types = [event["type"] for event in decoded]
    assert types == [
        "start",
        "start-step",
        "data-status",
        "text-start",
        "text-delta",
        "text-end",
        "finish-step",
        "finish",
    ]
    assert decoded[0]["messageId"].startswith("msg_")
    assert decoded[2] == {"type": "data-status", "data": {"etiqueta": "Pensando…"}, "transient": True}
    assert decoded[4]["delta"] == "No puedo derivar ahora."
    assert decoded[3]["id"] == decoded[4]["id"] == decoded[5]["id"]
    assert decoded[-1]["finishReason"] == "stop"


async def test_a_failed_classification_reports_the_policy_error(caplog):
    with caplog.at_level(logging.ERROR, logger="app"):
        decoded = await _decode(_service({"intent": "detalle-interno"}))
    assert [event["type"] for event in decoded] == [
        "start",
        "start-step",
        "data-status",
        "error",
        "finish-step",
        "finish",
    ]
    assert decoded[3] == {"type": "error", "errorText": POLICY_ERROR}
    assert decoded[-1]["finishReason"] == "error"
    assert "detalle-interno" not in json.dumps(decoded)
    assert "detalle-interno" in caplog.text  # el detalle sí queda en el log


class _Writer(FakeListChatModel):
    """Un nodo de respuesta que redacta por trozos y puede cortarse, como harán los caminos con modelo."""

    broken: bool = False

    async def _astream(self, *args, **kwargs):
        async for chunk in super()._astream(*args, **kwargs):
            yield chunk
            if self.broken:
                raise RuntimeError("corte del proveedor")


def _writing_service(model: _Writer) -> ChatService:
    async def reply(state: MessagesState) -> dict:
        return {"messages": [await model.ainvoke([HumanMessage("x")])]}

    node = REPLY_NODES[Intent.RECOMMENDATION]
    builder = StateGraph(MessagesState)
    builder.add_node(node, reply)
    builder.add_edge(START, node)
    builder.add_edge(node, END)
    return ChatService(builder.compile(), POLICY_ERROR)


async def test_a_reply_written_by_a_model_arrives_in_chunks_without_repeating():
    decoded = await _decode(_writing_service(_Writer(responses=["Hola mundo"])))
    deltas = [event["delta"] for event in decoded if event["type"] == "text-delta"]
    assert len(deltas) > 1 and "".join(deltas) == "Hola mundo"


async def test_failure_midway_closes_the_text_and_reports_the_error():
    decoded = await _decode(_writing_service(_Writer(responses=["Hola"], broken=True)))
    assert [event["type"] for event in decoded][-4:] == ["text-end", "error", "finish-step", "finish"]


async def test_only_what_the_model_writes_reaches_the_client_not_the_tool_traffic():
    answer_model = model(asks("meters_to_yards", meters=10), says("Son 10,94 yardas."))
    decoded = await _decode(_service({"intent": "consulta"}, answer_model))
    assert [event["delta"] for event in decoded if event["type"] == "text-delta"] == ["Son 10,94 yardas."]
    assert "meters_to_yards" not in json.dumps(decoded)


async def test_too_many_tool_rounds_report_the_policy_error():
    endless = model(*[asks("meters_to_yards", meters=1) for _ in range(MAX_TOOL_ROUNDS + 1)])
    decoded = await _decode(_service({"intent": "consulta"}, endless))
    assert [event["type"] for event in decoded][-3:] == ["error", "finish-step", "finish"]
    assert decoded[-1]["finishReason"] == "error"


def button_request(*ids: str):
    return asks("show_actions", actions=[{"id": action_id} for action_id in ids])


async def test_the_buttons_go_after_the_text_without_repeats():
    answer_model = model(button_request("hello", "hello"), button_request("hello"), says("Aquí tienes."))
    decoded = await _decode(_service({"intent": "consulta"}, answer_model))
    types = [event["type"] for event in decoded]
    assert types[-5:] == ["text-delta", "text-end", "data-actions", "finish-step", "finish"]
    assert decoded[-3]["data"] == {"botones": [{"etiqueta": "Saludar", "prompt": "Hola"}]}
    assert "Botones mostrados" not in json.dumps(decoded)


async def test_at_most_three_buttons():
    requests = [{"id": "buy", "params": {"meters": n, "fabric": "lino"}} for n in range(1, 6)]
    decoded = await _decode(_service({"intent": "consulta"}, model(asks("show_actions", actions=requests), says("x"))))
    (part,) = [event for event in decoded if event["type"] == "data-actions"]
    assert [b["etiqueta"] for b in part["data"]["botones"]] == [f"Comprar {n} m de lino" for n in (1, 2, 3)]


async def test_when_everything_is_discarded_only_the_text_arrives():
    decoded = await _decode(_service({"intent": "consulta"}, model(button_request("inventado"), says("Hola"))))
    types = [event["type"] for event in decoded]
    assert "data-actions" not in types and "text-delta" in types


async def test_a_failed_reply_sends_no_buttons():
    endless = model(*[button_request("hello") for _ in range(MAX_TOOL_ROUNDS + 1)])
    decoded = await _decode(_service({"intent": "consulta"}, endless))
    types = [event["type"] for event in decoded]
    assert "error" in types and "data-actions" not in types


async def test_a_catalog_query_shows_its_status_but_not_the_sql_nor_the_rows():
    answer_model = model(asks("query_catalog", question="¿Telas?"), says("Hay dos telas."))
    classifier = Classifier(StructuredFakeModel(reply={"intent": "consulta"}), "prompt")
    graph = build_graph(classifier, answer_model, behavior(), catalog_service()[0])
    decoded = await _decode(ChatService(graph, POLICY_ERROR))
    assert [e["data"]["etiqueta"] for e in decoded if e["type"] == "data-status"] == ["Pensando…", "Consultando…"]
    assert [e["delta"] for e in decoded if e["type"] == "text-delta"] == ["Hay dos telas."]
    raw = json.dumps(decoded)
    assert "SELECT" not in raw and "Drill" not in raw


PRODUCTS = products_service(variant("A", "Lino", "Rojo"), variant("B", "Drill", "Azul"))


async def _with_interface(answer_model, intent: str = "consulta") -> list[dict]:
    classifier = Classifier(StructuredFakeModel(reply={"intent": intent}), "prompt")
    graph = build_graph(classifier, answer_model, behavior(), products=PRODUCTS)
    return await _decode(ChatService(graph, POLICY_ERROR))


async def test_cards_table_and_buttons_come_after_the_text_in_that_order_with_database_data():
    decoded = await _with_interface(
        model(
            asks("show_product_cards", skus=["A", "B", "A"]),
            asks("show_comparison_table", skus=["A", "B"]),
            button_request("hello"),
            says("Mira estas."),
        )
    )
    types = [event["type"] for event in decoded]
    assert types[-5:] == ["data-product_cards", "data-comparison_table", "data-actions", "finish-step", "finish"]
    assert types.index("text-end") < types.index("data-product_cards")
    (cards,) = [e for e in decoded if e["type"] == "data-product_cards"]
    assert [item["sku"] for item in cards["data"]["items"]] == ["A", "B"]
    assert cards["data"]["items"][0] == {
        "id": 1, "sku": "A", "nombre": "Lino", "color": "Rojo", "precio_metro": 10.0, "moneda": "PEN",
        "imagen_miniatura_url": "t", "imagen_url": "i",
    }  # fmt: skip
    (table,) = [e for e in decoded if e["type"] == "data-comparison_table"]
    assert table["data"]["columnas"] == ["Lino · Rojo", "Drill · Azul"]
    assert table["data"]["filas"][0] == {"atributo": "Precio por metro", "valores": ["S/ 10.00", "S/ 10.00"]}


async def test_a_run_without_interface_tools_sends_neither_cards_nor_table():
    decoded = await _with_interface(model(says("Solo texto.")))
    types = {event["type"] for event in decoded}
    assert not types & {"data-product_cards", "data-comparison_table"}


async def test_a_failed_reply_sends_neither_cards_nor_table():
    endless = model(*[asks("show_product_cards", skus=["A"]) for _ in range(MAX_TOOL_ROUNDS + 1)])
    decoded = await _with_interface(endless)
    types = {event["type"] for event in decoded}
    assert "error" in types and not types & {"data-product_cards", "data-comparison_table"}


async def test_a_frontend_action_button_reaches_the_client_with_its_method_and_params():
    classifier = Classifier(StructuredFakeModel(reply={"intent": "consulta"}), "prompt")
    detail = behavior().model_copy(
        update={
            "actions": [
                ActionDefinition(
                    id="detail",
                    label="Ver detalle",
                    frontend_action="ver_detalle",
                    when="Con una tela.",
                    params=[ActionParam(name="sku", type="text", description="El sku")],
                )
            ]
        }
    )
    answer_model = model(asks("show_actions", actions=[{"id": "detail", "params": {"sku": "A"}}]), says("Listo"))
    decoded = await _decode(ChatService(build_graph(classifier, answer_model, detail), POLICY_ERROR))
    (part,) = [event for event in decoded if event["type"] == "data-actions"]
    assert part["data"]["botones"] == [
        {"etiqueta": "Ver detalle", "accion": {"nombre": "ver_detalle", "parametros": {"sku": "A"}}}
    ]


class FixedContact:
    async def link_for(self, message: str) -> ContactLink:
        return ContactLink(label="Hablar con un asesor", url="https://wa.me/519?text=hola", reason="Cotización")


async def test_the_contact_button_comes_after_the_text_and_before_the_buttons():
    classifier = Classifier(StructuredFakeModel(reply={"intent": "contacto"}), "prompt")
    graph = build_graph(classifier, model(says("x")), behavior(), contact=FixedContact())  # type: ignore[arg-type]
    decoded = await _decode(ChatService(graph, POLICY_ERROR))
    types = [event["type"] for event in decoded]
    assert types[-3:] == ["data-contact", "finish-step", "finish"]
    assert types.index("text-end") < types.index("data-contact")
    (part,) = [event for event in decoded if event["type"] == "data-contact"]
    assert part["data"] == {
        "etiqueta": "Hablar con un asesor",
        "url": "https://wa.me/519?text=hola",
        "motivo": "Cotización",
    }
    assert [e["data"]["etiqueta"] for e in decoded if e["type"] == "data-status"] == ["Pensando…", "Preparando…"]
    assert [e["delta"] for e in decoded if e["type"] == "text-delta"] == ["Te paso con un asesor."]


async def test_without_a_contact_service_the_path_answers_it_cannot_refer_and_sends_no_button():
    decoded = await _decode(_service({"intent": "contacto"}))
    types = {event["type"] for event in decoded}
    assert "data-contact" not in types
    assert [e["delta"] for e in decoded if e["type"] == "text-delta"] == ["No puedo derivar ahora."]


async def test_a_message_flagged_by_moderation_streams_only_the_fixed_text():
    async def check(text: str) -> bool:
        return True

    classifier = Classifier(StructuredFakeModel(reply={"intent": "consulta"}), "prompt")
    graph = build_graph(classifier, model(says("x")), behavior(), moderation=ModerationService(check))
    decoded = await _decode(ChatService(graph, POLICY_ERROR))
    types = [event["type"] for event in decoded]
    assert types == ["start", "start-step", "text-start", "text-delta", "text-end", "finish-step", "finish"]
    assert decoded[3]["delta"] == "Texto-de-moderacion"


async def test_every_run_uses_the_single_conversation_thread():
    seen = []

    class Spy:
        async def astream(self, state, config, **kwargs):
            seen.append(config)
            return
            yield

    events = [event async for event in ChatService(Spy(), POLICY_ERROR).stream_events("hola")]  # type: ignore[arg-type]
    assert [config["configurable"] for config in seen] == [{"thread_id": "1"}] and events[-1] == DONE


async def test_the_recommendation_path_also_sends_its_cards_and_table():
    """El camino de recomendación tiene su propio nodo de tools: de ahí también salen las partes."""
    decoded = await _with_interface(
        model(
            asks("show_product_cards", skus=["A", "B"]), asks("show_comparison_table", skus=["A", "B"]), says("Mira.")
        ),
        intent="recomendacion",
    )
    types = [event["type"] for event in decoded]
    assert "data-product_cards" in types and "data-comparison_table" in types


class Store:
    """Almacén en memoria: guarda en orden lo que le piden, o falla si se le indica."""

    def __init__(self, fail: Exception | None = None) -> None:
        self.saved: list[tuple[str, list[dict]]] = []
        self.fail = fail

    async def save(self, role: str, parts: list[dict]) -> None:
        if self.fail:
            raise self.fail
        self.saved.append((role, parts))


def _stored(store: Store, graph) -> ChatService:
    return ChatService(graph, POLICY_ERROR, store)


def _interface_graph(answer_model, intent: str = "consulta"):
    classifier = Classifier(StructuredFakeModel(reply={"intent": intent}), "prompt")
    return build_graph(classifier, answer_model, behavior(), products=PRODUCTS)


async def test_the_client_message_and_the_answer_with_its_parts_are_saved_in_display_order():
    store = Store()
    answer_model = model(asks("show_product_cards", skus=["A", "B"]), button_request("hello"), says("Mira estas."))
    decoded = await _decode(_stored(store, _interface_graph(answer_model)))
    assert [role for role, _ in store.saved] == ["user", "assistant"]
    assert store.saved[0][1] == [{"type": "text", "text": "hola"}]
    types = [part["type"] for part in store.saved[1][1]]
    assert types == ["text", "data-product_cards", "data-actions"]
    assert store.saved[1][1][0]["text"] == "Mira estas."
    # Lo guardado es lo mismo que se envió, sin los avisos de avance.
    sent = [event for event in decoded if event["type"] in types[1:]]
    assert [part for part in store.saved[1][1][1:]] == sent


async def test_a_failed_answer_saves_the_question_but_no_answer():
    store = Store()
    endless = model(*[asks("show_product_cards", skus=["A"]) for _ in range(MAX_TOOL_ROUNDS + 1)])
    await _decode(_stored(store, _interface_graph(endless)))
    assert [role for role, _ in store.saved] == ["user"]


async def test_a_rejected_message_is_saved_with_the_fixed_text():
    store = Store()
    graph = _interface_graph(model(says("no")), intent="fuera_de_tema")
    await _decode(_stored(store, graph))
    assert [role for role, _ in store.saved] == ["user", "assistant"]
    assert store.saved[1][1] == [{"type": "text", "text": "Respuesta de fuera_de_tema"}]


async def test_a_failing_store_never_breaks_the_chat_nor_logs_secrets(caplog):
    store = Store(fail=ConnectionError("postgresql://app:clave-secreta@host/base"))
    with caplog.at_level(logging.WARNING, logger="app.chat"):
        decoded = await _decode(_stored(store, _interface_graph(model(says("Hola")))))
    types = [event["type"] for event in decoded]
    assert "text-delta" in types and types[-1] == "finish" and "error" not in types
    assert "no se pudo guardar" in caplog.text and "clave-secreta" not in caplog.text and "hola" not in caplog.text
