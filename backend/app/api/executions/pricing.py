from collections.abc import Mapping
from decimal import ROUND_HALF_UP, Decimal

from ...assistant.behavior import ModelPrice
from ...assistant.telemetry import TokenUsage

MILLION = Decimal(1_000_000)
# numeric(10, 6) en la base: seis decimales.
SIX_DECIMALS = Decimal("0.000001")


def cost_usd(usage: Mapping[str, TokenUsage], pricing: Mapping[str, ModelPrice]) -> Decimal | None:
    """Costo de una petición, o None si no se puede saber.

    Suma todas las llamadas (clasificador, SQL, respuesta...). Un valor parcial engañaría: basta un modelo sin
    precio para que el costo completo quede en None; los tokens sí se guardan aparte.
    """
    if not usage or any(model not in pricing for model in usage):
        return None
    total = sum(
        (
            Decimal(tokens.input) * Decimal(str(pricing[model].input_per_million))
            + Decimal(tokens.output) * Decimal(str(pricing[model].output_per_million))
        )
        / MILLION
        for model, tokens in usage.items()
    )
    return Decimal(total).quantize(SIX_DECIMALS, rounding=ROUND_HALF_UP)
