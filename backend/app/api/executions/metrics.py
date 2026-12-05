import logging
import time
from typing import Any

logger = logging.getLogger("app.metrics")

NAMESPACE = "Romantex/Asistente"
# Nombre de la métrica → unidad de CloudWatch. Los valores sin dato no se escriben: un 0 falso distorsiona el promedio.
UNITS = {
    "LatencyMs": "Milliseconds",
    "FirstTextMs": "Milliseconds",
    "InputTokens": "Count",
    "OutputTokens": "Count",
    "CostUsd": "None",
    "Errors": "Count",
}


def build_emf(intent: str, values: dict[str, float | None]) -> dict[str, Any]:
    """El objeto en el formato embebido de CloudWatch (EMF): el bloque `_aws` declara qué campos son métricas."""
    present = {name: value for name, value in values.items() if value is not None}
    return {
        "_aws": {
            "Timestamp": int(time.time() * 1000),
            "CloudWatchMetrics": [
                {
                    "Namespace": NAMESPACE,
                    "Dimensions": [["Intent"]],
                    "Metrics": [{"Name": name, "Unit": UNITS[name]} for name in present],
                }
            ],
        },
        "Intent": intent,
        **present,
    }


def emit_metrics(
    *,
    intent: str,
    total_ms: int,
    first_text_ms: int | None,
    input_tokens: int | None,
    output_tokens: int | None,
    cost_usd: float | None,
    error: bool,
) -> None:
    """Escribe la línea de métricas de una respuesta; CloudWatch Logs la convierte en métricas sin llamadas extra."""
    payload = build_emf(
        intent,
        {
            "LatencyMs": total_ms,
            "FirstTextMs": first_text_ms,
            "InputTokens": input_tokens,
            "OutputTokens": output_tokens,
            "CostUsd": cost_usd,
            "Errors": 1 if error else 0,
        },
    )
    logger.info("métricas de la respuesta (%s)", intent, extra={"emf": payload})
