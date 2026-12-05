import json
import logging

from app.api.executions.metrics import NAMESPACE, build_emf, emit_metrics
from app.common.logging import JsonFormatter


def test_the_emf_object_declares_namespace_dimension_and_each_present_metric():
    emf = build_emf("consulta", {"LatencyMs": 900, "FirstTextMs": 120, "CostUsd": None, "Errors": 0})
    (declaration,) = emf["_aws"]["CloudWatchMetrics"]
    assert declaration["Namespace"] == NAMESPACE == "Romantex/Asistente"
    assert declaration["Dimensions"] == [["Intent"]]
    assert [metric["Name"] for metric in declaration["Metrics"]] == ["LatencyMs", "FirstTextMs", "Errors"]
    assert emf["Intent"] == "consulta" and emf["LatencyMs"] == 900 and "CostUsd" not in emf


def test_a_failed_response_reports_the_error_and_no_invented_tokens(caplog):
    with caplog.at_level(logging.INFO, logger="app.metrics"):
        emit_metrics(
            intent="consulta", total_ms=50, first_text_ms=None, input_tokens=None, output_tokens=None,
            cost_usd=None, error=True,
        )  # fmt: skip
    line = json.loads(JsonFormatter().format(caplog.records[0]))
    assert line["Errors"] == 1 and line["LatencyMs"] == 50
    assert not {"InputTokens", "OutputTokens", "CostUsd", "FirstTextMs"} & set(line)
    assert "InputTokens" not in [m["Name"] for m in line["_aws"]["CloudWatchMetrics"][0]["Metrics"]]
