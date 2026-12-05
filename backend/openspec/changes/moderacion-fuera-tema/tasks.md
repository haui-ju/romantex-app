## 1. Configuración

- [x] 1.1 `MODERATION_MODEL` en `ServerSettings` (por defecto `omni-moderation-latest`) y en `.env.example`, con pruebas

## 2. Caja de moderación

- [x] 2.1 `assistant/moderation/`: modelos, errores, servicio sobre una función `check` y fábrica con el cliente de OpenAI
- [x] 2.2 Pruebas del servicio y de la fábrica (sin modelo, `FAKE_LLM`, con modelo)

## 3. Textos fijos y política

- [x] 3.1 Renombrar `PlaceholderNode` → `FixedReplyNode`, `placeholder_replies` → `fixed_replies` y `PLACEHOLDER_INTENTS` → `FIXED_REPLY_INTENTS`; quitar «provisional» del texto de fuera de tema
- [x] 3.2 `moderated_reply` en la política (v9), modelo y pruebas del lector

## 4. Nodo y grafo

- [x] 4.1 `agent/nodes/moderate.py` (`ModerateNode`, falla abierta con log) y `flagged` en el estado
- [x] 4.2 `graph.py` y `factory.py`: `START → moderate → moderated | classify`; sin servicio empieza en `classify`
- [x] 4.3 `ChatService` transmite el nodo `moderated` (`MODERATED_NODE`)

## 5. Inyección de prompt

- [x] 5.1 `evals/injection-cases.yaml` y `--casos` en la evaluación; prueba de que el archivo es válido y no copia el prompt
- [x] 5.2 Prueba estructural: el mensaje del cliente nunca entra en un prompt del sistema
- [x] 5.3 Medir los casos de inyección con el clasificador real y una corrida por el agente completo buscando fugas de prompts

## 6. Cierre

- [x] 6.1 Pruebas del nodo, del grafo y del flujo SSE; `PATRON.md`, README y niveles de la prueba de arquitectura
- [x] 6.2 Suite, `ruff`, `pyright` y verificación real con un mensaje ofensivo
