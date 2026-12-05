# Design

## Context

Evidencia: `OpenAIInvalidRequestError: 400 - No tool output found for function call` tras cortar el cliente y con dos chats a la vez; 2 pedidos sin resultado en el checkpoint.

## Goals / Non-Goals

**Goals:** que ningún corte inutilice la conversación y quitar los errores observados.

**Non-Goals:** varios usuarios; bloqueo entre varias tareas de Fargate.

## Decisions

**1. Limpiar al leer** (`nodes/history.py`): un corte o un reinicio pueden ocurrir siempre, así que la garantía se pone en lo que se envía. El estado no se reescribe.

**2. Un `asyncio.Lock` por proceso** para la única conversación.

**3. `tool_choice="required"` en la primera ronda de consulta**, solo con tools de datos. *Descartado:* reforzar el prompt, que ya lo pedía y no se cumplía. Recomendación no se fuerza: su prompt permite preguntar antes de buscar.

**4. Preferencias:** el extractor recibe lo ya guardado y el prompt pide solo hechos duraderos.

## Risks / Trade-offs

- [Con varias tareas el bloqueo no se comparte] → la limpieza del historial sigue protegiendo.
- [Un mensaje espera a que termine el anterior] → una sola conversación.
- [Preguntas generales de telas también consultan] → algo más de latencia.
