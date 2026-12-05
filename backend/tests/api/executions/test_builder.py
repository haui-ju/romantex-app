from app.api.executions.builder import build_execution, intent_of
from app.assistant.agent import MODERATED_NODE, REPLY_NODES
from app.assistant.behavior import ModelPrice
from app.assistant.intent import Intent
from app.assistant.telemetry import RunRecorder

PRICING = {"luna": ModelPrice(input_per_million=2, output_per_million=8)}


def build(recorder: RunRecorder | None = None, **options):
    values = {
        "reply_node": REPLY_NODES[Intent.DATA_QUERY],
        "card_ids": [],
        "contacted": False,
        "first_text_ms": 120,
        "total_ms": 900,
        "pricing": PRICING,
        **options,
    }
    return build_execution(recorder=recorder or RunRecorder(), **values)  # type: ignore[arg-type]


def test_each_reply_node_maps_to_its_intent():
    assert [intent_of(node, False) for node in REPLY_NODES.values()] == list(REPLY_NODES)


def test_a_moderation_rejection_counts_as_off_topic():
    assert intent_of(MODERATED_NODE, False) is Intent.OFF_TOPIC


def test_without_a_speaking_node_the_contact_button_decides():
    assert intent_of(None, True) is Intent.CONTACT and intent_of(None, False) is Intent.OFF_TOPIC


def test_a_query_with_cards_and_tokens_fills_the_row():
    recorder = RunRecorder()
    recorder.add_usage("luna", 1000, 500)
    recorder.model_by_node[REPLY_NODES[Intent.DATA_QUERY]] = "luna"
    recorder.add_query("SELECT 1", ok=True, retries=1)
    row = build(recorder, card_ids=[3, 3, 5])
    assert (row.intencion, row.sql_generado, row.sql_ok, row.reintentos) == (Intent.DATA_QUERY, "SELECT 1", True, 1)
    assert row.telas_mostradas == [3, 5] and row.derivo_whatsapp is False and row.desde_cache is False
    assert (row.tokens_entrada, row.tokens_salida, str(row.costo_usd), row.modelo_respuesta) == (
        1000,
        500,
        "0.006000",
        "luna",
    )


def test_without_query_or_usage_those_columns_stay_empty():
    row = build(reply_node=MODERATED_NODE, first_text_ms=None)
    assert (row.sql_generado, row.sql_ok, row.reintentos) == (None, None, 0)
    assert (row.tokens_entrada, row.tokens_salida, row.costo_usd, row.modelo_respuesta) == (None, None, None, None)
    assert row.intencion is Intent.OFF_TOPIC and row.ms_primer_evento is None


def test_a_request_with_a_cache_hit_is_marked_as_from_the_cache():
    recorder = RunRecorder()
    assert build(recorder).desde_cache is False
    recorder.add_cache_hit()
    assert build(recorder).desde_cache is True
