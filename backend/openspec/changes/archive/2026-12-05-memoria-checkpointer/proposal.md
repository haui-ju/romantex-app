## Why

Cada mensaje parte de cero: «compáralas» o «¿y en azul?» no funcionan porque el agente no recuerda de qué hablaban. `solucion.md` §7 define la memoria de corto plazo con el checkpointer de LangGraph en PostgreSQL (esquema `chat`, `thread_id = 1`) y las preferencias del cliente en el estado; las tablas del checkpointer ya las crea el cargador.

## What Changes

- **Checkpointer:** `AsyncPostgresSaver` sobre `DATABASE_URL_APP` con `search_path=chat`; el grafo se compila con él y `ChatService` ejecuta siempre con `thread_id = "1"` (un único historial por ahora). La conexión se abre y se cierra en el `lifespan` de FastAPI. Sin base configurada o con `FAKE_LLM` el agente funciona sin memoria.
- **Recorte para el modelo:** al modelo solo se le envían los últimos `limits.history_messages` mensajes (por defecto 10, de la política), empezando siempre en un mensaje del cliente; el estado guarda todo.
- **Preferencias en el estado:** campo `preferences` (lista de textos cortos) y un nodo `learn` tras los caminos de consulta y recomendación que, con un modelo y el prompt `preferences-prompt.md`, extrae lo que el cliente dijo de sí («tiene gatos», «prefiere tonos claros»). Las preferencias llegan al modelo como **datos** en un mensaje aparte, nunca dentro del prompt del sistema, con tope de cantidad y de largo.
- **Lo rechazado se olvida:** los caminos de texto fijo (moderación y fuera de tema) quitan del estado el mensaje del cliente que rechazaron, para que un intento de inyección no vuelva a llegar al modelo en turnos posteriores.
- Nueva caja `assistant/memory/`; versión del perfil 9 → 10.

## Capabilities

### New Capabilities
- `memoria-corto-plazo`: checkpointer, hilo único, recorte, preferencias en el estado y olvido de lo rechazado.

### Modified Capabilities
- `agente-conversacional`: el paso `learn` al final de los caminos con modelo.
- `comportamiento-agente`: `limits.history_messages` y `preferences-prompt.md`.
- `servidor-api`: ciclo de vida de la conexión de la memoria.

## Impact

- Código: `assistant/memory/` (nueva), `agent/nodes/learn.py`, `agent/nodes/model.py`, `agent/nodes/fixed_reply.py`, `agent/nodes/cycle.py`, `graph.py`, `factory.py`, `state.py`, `behavior/`, `api/chat/service.py` y `main.py`.
- Datos: `behavior-agent/preferences-prompt.md`, `policy.yaml` (v10).
- Sin cambios de base: las tablas `checkpoint*` ya existen (paso `checkpointer` del cargador).
- Fuera de alcance: persistir los mensajes que ve la interfaz (B24), el Store de largo plazo (B28), varias conversaciones.
