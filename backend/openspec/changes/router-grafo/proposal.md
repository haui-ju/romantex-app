# Proposal

## Why

El clasificador de intención ya está construido (B11) y medido (B12), pero `POST /chat` no lo usa: todo mensaje va al mismo nodo. `solucion.md` §5 define un router que manda cada pregunta por su camino. Este change lo conecta al grafo con caminos de relleno, para ver la bifurcación antes de darle contenido a cada uno.

## What Changes

- **El grafo se bifurca:** un nodo clasifica la intención y una arista condicional lleva a uno de cuatro nodos (consulta de datos, recomendación, contacto, fuera de tema).
- **Respuesta fija por camino**, escrita en `behavior-agent/policy.yaml`.
- **BREAKING (interno):** se quita el nodo `answer` que redactaba con OpenAI. El chat deja de conversar con el modelo hasta que los caminos tengan contenido (B17, B19, B21).
- **Estado de avance:** antes de clasificar, el flujo emite `data-status` «Entendiendo tu consulta…».
- **Fallo del clasificador:** el cliente recibe el error del flujo con `messages.model_error`; no hay camino por defecto.
- **El agente ahora requiere `OPENAI_API_KEY` y `ROUTER_MODEL`.** Con `FAKE_LLM` usa un clasificador falso, sin red.
- `.env.example` sugiere `ROUTER_MODEL=gpt-6-luna`: en las 40 frases de B12 tuvo el mismo acierto que `gpt-5-nano` (40/40) con una mediana de 0,8 s frente a 4,1 s.
- **Fuera de alcance:** contenido real de cada camino (B17, B19, B21), tools (B14), moderación (B22), memoria (B23), guardar la intención (B25), caché y reintentos propios (B26).

## Capabilities

### New Capabilities

### Modified Capabilities
- `agente-conversacional`: el agente clasifica, se bifurca en cuatro caminos con respuesta fija y avisa el avance; cambian el modelo que necesita y el comportamiento con `FAKE_LLM`.
- `servidor-api`: el flujo de `POST /chat` incluye `data-status` y el texto de la respuesta es el del camino elegido.
- `comportamiento-agente`: la política define el texto de avance y la respuesta fija de cada intención; el prompt de sistema no se envía a ningún modelo hasta que vuelva un nodo que redacte.

## Impact

- **Código:** `assistant/agent/` (grafo, estado, armado del agente, Studio, clasificador falso), `api/chat/service.py`, `assistant/behavior/models.py`, `main.py`, `behavior-agent/policy.yaml` (`version: 2`), `.env.example`, README, `PATRON.md` y `pasos-app.md`.
- **Pruebas:** cambian las del grafo, del servicio de chat, de los endpoints y del comportamiento.
- **Dependencias y base de datos:** sin cambios.
- **Costo:** una llamada al modelo del router por mensaje.
