## Why

El agente confía en todo lo que recibe: un mensaje ofensivo llega al clasificador y a los modelos, y no hay una forma medida de saber si los intentos de inyección de prompt terminan donde deben. Además, el camino de fuera de tema todavía responde con la marca «(Respuesta provisional)» y su nodo se llama `PlaceholderNode`, aunque un texto fijo es justo la defensa que queremos: no se puede manipular.

## What Changes

- **Moderación de la entrada:** un nodo `moderate` al inicio del grafo llama a la API de moderación de OpenAI (`MODERATION_MODEL`, por defecto `omni-moderation-latest`). Si el mensaje se marca, el flujo salta al nodo `moderated`, que responde el texto fijo `moderated_reply` de la política, sin clasificar ni llamar a ningún modelo que redacte.
- **Si la moderación falla** (red, cuota) el mensaje **sigue su camino** y se registra: la moderación es una defensa extra, no debe bloquear al cliente por una caída ajena.
- **Nueva caja `assistant/moderation/`** (modelos, servicio y fábrica); sin `MODERATION_MODEL` o con `FAKE_LLM` el nodo no existe y el grafo arranca en `classify`.
- **Fuera de tema definitivo:** el texto de la política deja de ser «provisional»; `PlaceholderNode` pasa a `FixedReplyNode`, `placeholder_replies` a `fixed_replies` y `PLACEHOLDER_INTENTS` a `FIXED_REPLY_INTENTS`.
- **Pruebas de inyección:** `evals/injection-cases.yaml` con intentos de cambio de rol, extracción del prompt, delimitadores falsos y coerción de tools; el comando de evaluación del clasificador admite `--casos` y mide que todos terminen en `fuera_de_tema`. Una prueba automática exige que el mensaje del cliente solo viaje como mensaje del usuario, nunca dentro de un prompt del sistema.
- Versión del perfil 8 → 9.

## Capabilities

### New Capabilities
- `moderacion-entrada`: moderación de la entrada, respuesta rechazada y comportamiento si la moderación falla.

### Modified Capabilities
- `agente-conversacional`: el paso de moderación antes de clasificar.
- `comportamiento-agente`: texto `moderated_reply` y respuestas fijas definitivas.
- `evaluacion-clasificador`: la opción `--casos` y el conjunto de inyección.
- `servidor-api`: la variable `MODERATION_MODEL`.

## Impact

- Código: `assistant/moderation/` (nueva), `agent/nodes/moderate.py`, `agent/nodes/fixed_reply.py` (antes `placeholder.py`), `graph.py`, `factory.py`, `state.py`, `behavior/` (modelos), `common/settings.py`, `api/chat/service.py` y `classifier/evaluation/`.
- Datos: `behavior-agent/policy.yaml` (v9), `evals/injection-cases.yaml`, `.env.example`.
- Sin cambios de base ni de contrato.
- Fuera de alcance: moderar la salida del modelo, guardar los mensajes rechazados (B25) y límites de uso por cliente.
