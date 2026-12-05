from decimal import Decimal

from app.api.executions.pricing import cost_usd
from app.assistant.behavior import ModelPrice
from app.assistant.telemetry import TokenUsage

PRICING = {
    "luna": ModelPrice(input_per_million=2, output_per_million=8),
    "sol": ModelPrice(input_per_million=0.5, output_per_million=1.5),
}


def test_one_model_is_priced_per_million_tokens():
    assert cost_usd({"luna": TokenUsage(1000, 500)}, PRICING) == Decimal("0.006000")


def test_every_call_of_the_request_is_added_up():
    usage = {"luna": TokenUsage(1000, 500), "sol": TokenUsage(2000, 1000)}
    assert cost_usd(usage, PRICING) == Decimal("0.008500")


def test_a_model_without_price_leaves_the_whole_cost_unknown():
    usage = {"luna": TokenUsage(1000, 500), "otro": TokenUsage(1, 1)}
    assert cost_usd(usage, PRICING) is None


def test_without_any_reported_usage_there_is_no_cost():
    assert cost_usd({}, PRICING) is None


def test_the_cost_is_rounded_to_the_six_decimals_of_the_column():
    assert cost_usd({"sol": TokenUsage(1, 1)}, PRICING) == Decimal("0.000002")
