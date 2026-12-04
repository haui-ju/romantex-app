# Proposal

## Why

El agente de B8 responde todo con un solo nodo. El plan (`solucion.md` §3) es un router que decide el camino de cada pregunta (consulta de datos, recomendación, contacto o fuera de tema), y su calidad es clave: un error de clasificación manda al cliente por un camino equivocado. Se construye **antes** de conectarlo al grafo (B13) y de medirlo (B12) para aprender y probar la pieza sola: una función que lee el mensaje y devuelve una intención con salida estructurada.

## What Changes

- **Nuevo módulo `app/assistant/classifier/`**:
  - `models.py`: `Intent` (enum con las cuatro intenciones, con los valores exactos de `chat.ejecuciones.intencion`: `consulta`, `recomendacion`, `contacto`, `fuera_de_tema`) y `Classification` (schema Pydantic de la salida estructurada).
  - `service.py`: `Classifier`, que recibe el modelo y el prompt, usa `with_structured_output` (por dentro, tool calling) y expone `classify(mensaje) -> Intent`.
  - `__main__.py`: `uv run python -m app.assistant.classifier "frase" …` imprime la intención de cada frase, para probarlo a mano con OpenAI real.
- **Prompt propio del clasificador** en `behavior-agent/classifier-prompt.md` (un prompt por tarea, no por modelo): define cada intención con ejemplos y casos de borde. El lector de `behavior/` lo carga y valida al arrancar, igual que `system-prompt.md`.
- **Modelo configurable**: variable `ROUTER_MODEL` (en `ServerSettings`, `.env` y `.env.example`), distinta de `ANSWER_MODEL`, para poder usar un modelo pequeño y rápido solo para clasificar.
- **Todavía no está dentro del grafo ni de `POST /chat`**: eso es B13. Tampoco se mide su acierto (B12).
- **Fuera de alcance:** conectar al grafo o al servidor; el estado `data-status`; moderación y defensa contra inyección (B22); qué hacer cuando la clasificación falla (se decide en B13); esfuerzo de razonamiento y límites de tokens (B26); guardar la intención en `chat.ejecuciones` (B24).

## Capabilities

### New Capabilities
- `clasificador-intencion`: clasificar un mensaje en una de las cuatro intenciones con salida estructurada, con modelo y prompt configurables.

### Modified Capabilities
- `comportamiento-agente`: el comportamiento incluye el prompt del clasificador (`classifier-prompt.md`), que también se valida al arrancar.

## Impact

- **Código:** nuevo `backend/app/assistant/classifier/`; cambian `assistant/behavior/` (`models.py`, `reader.py`), `common/settings.py`, `assistant/agent/model.py` (constructor del modelo del router); nuevo `backend/behavior-agent/classifier-prompt.md`; `.env.example`; `PATRON.md`, README y `pasos-app.md`.
- **Pruebas:** las del lector de `behavior/` ganan el segundo archivo; pruebas nuevas del clasificador con un modelo falso (sin red); una prueba que compara los valores de `Intent` con el `CHECK` de `db/04-chat.sql`.
- **Dependencias:** ninguna nueva.
- **API y servidor:** sin cambios visibles; el servidor ahora exige que exista `classifier-prompt.md` para arrancar.
