from collections.abc import Mapping, Sequence

from ...assistant.agent import MODERATED_NODE, REPLY_NODES
from ...assistant.behavior import ModelPrice
from ...assistant.intent import Intent
from ...assistant.telemetry import RunRecorder
from .models import Execution
from .pricing import cost_usd

INTENT_BY_NODE = {node: intent for intent, node in REPLY_NODES.items()}


def intent_of(reply_node: str | None, contacted: bool) -> Intent:
    """La intención del camino que respondió. chat.ejecuciones solo admite estos cuatro valores.

    Un rechazo de la moderación cuenta como fuera de tema. Si ningún camino emitió texto (el de contacto puede
    entregar solo el botón) se decide por el botón.
    """
    if reply_node == MODERATED_NODE:
        return Intent.OFF_TOPIC
    if reply_node in INTENT_BY_NODE:
        return INTENT_BY_NODE[reply_node]
    return Intent.CONTACT if contacted else Intent.OFF_TOPIC


def build_execution(
    *,
    reply_node: str | None,
    recorder: RunRecorder,
    card_ids: Sequence[int],
    contacted: bool,
    first_text_ms: int | None,
    total_ms: int,
    pricing: Mapping[str, ModelPrice],
    intent: Intent | None = None,
    error: str | None = None,
) -> Execution:
    """Arma la fila con lo que se vio en el flujo (tarjetas, contacto, tiempos) y lo que anotó el recolector."""
    query = recorder.last_query
    return Execution(
        # Una respuesta fallida puede no tener texto: ahí manda la intención clasificada.
        intencion=intent or intent_of(reply_node, contacted),
        sql_generado=query.sql if query else None,
        sql_ok=query.ok if query else None,
        reintentos=query.retries if query else 0,
        telas_mostradas=list(dict.fromkeys(card_ids)),
        derivo_whatsapp=contacted,
        # Alguna consulta de la petición salió de la caché (la respuesta la redacta el modelo igual).
        desde_cache=recorder.cache_hits > 0,
        ms_primer_evento=first_text_ms,
        ms_total=total_ms,
        modelo_respuesta=recorder.model_by_node.get(reply_node) if reply_node else None,
        # None si nadie los reportó (modelo falso): NULL en la base es más honesto que un 0.
        tokens_entrada=recorder.input_tokens,
        tokens_salida=recorder.output_tokens,
        costo_usd=cost_usd(recorder.usage, pricing),
        error=error,
    )
