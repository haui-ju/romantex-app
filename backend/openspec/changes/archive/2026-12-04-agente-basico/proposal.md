# Proposal

## Why

El servidor de B7 ya existe pero `POST /chat` devuelve una respuesta fija. Falta el agente: la pieza que conversa con OpenAI. B8 construye la versión más pequeña posible (un grafo de LangGraph con un solo nodo que llama al modelo) y la conecta a `POST /chat` con respuesta en streaming, para aprender y poder probar de punta a punta cada concepto antes de que B9 a B26 le sumen comportamiento, router, tools y memoria.

## What Changes

- **Agente:** un grafo de LangGraph con un solo nodo que llama al modelo de OpenAI (LangChain) y responde al mensaje del usuario. Sin memoria (cada petición es independiente; el checkpointer llega en B23).
- **`POST /chat` pasa a SSE mínimo:** la respuesta es un flujo `text/event-stream` con el texto por trozos (`{"texto": "..."}`), un evento de error si el modelo falla a mitad y un cierre `[DONE]`. Sin el contrato formal del AI SDK (B10).
- **Configuración en `.env`:** `OPENAI_API_KEY` y `ANSWER_MODEL` (el modelo que redacta la respuesta; `ROUTER_MODEL` y `SQL_MODEL` llegan con sus changes).
- **`FAKE_LLM`:** un modelo falso que responde sin red, solo para pruebas automáticas y ensayos de carga; nunca activo por defecto y avisa en el log cuando está encendido.
- **LangSmith (solo local):** trazas opcionales de cada ejecución del grafo con `LANGSMITH_TRACING`, `LANGSMITH_API_KEY` y `LANGSMITH_PROJECT`; apagadas por defecto.
- **LangGraph Studio:** `langgraph.json` para abrir el grafo con `langgraph dev` y ver cada paso.
- **Sin clave o sin modelo:** el servidor sigue arrancando (B7), pero `POST /chat` responde 503 con un mensaje en español.
- **Estructura:** nacen `app/agent/` (modelo y grafo) y `app/chat/service.py` y `app/chat/sse.py`, siguiendo `PATRON.md`.
- **Fuera de alcance:** personalidad en `behavior-agent/` (B9), contrato formal del stream y partes (B10), clasificador y router (B11 a B13), tools (B14), memoria (B23), historial (B24), caché y reintentos (B26), `ROUTER_MODEL` y `SQL_MODEL`, esfuerzo de razonamiento del modelo.

## Capabilities

### New Capabilities
- `agente-conversacional`: el agente de un solo nodo que responde con el modelo configurado, con modelo falso para pruebas, trazas opcionales en LangSmith y el grafo abrible en LangGraph Studio.

### Modified Capabilities
- `servidor-api`: el requisito «Endpoint de chat esqueleto» pasa a ser un endpoint con streaming SSE que usa el agente, y responde 503 si el agente no está configurado.

## Impact

- **Código nuevo:** `backend/app/agent/`, `backend/app/chat/service.py` y `sse.py`, `backend/langgraph.json`, más cambios en `chat/router.py`, `chat/schemas.py`, `core/settings.py`, `core/tracing.py` (nuevo) y `main.py`.
- **Dependencias:** `langgraph`, `langchain-openai` y `langsmith` en producción; `langgraph-cli[inmem]` en el grupo de desarrollo (Studio). `uv.lock` cambia; el CI las instala con `uv sync --frozen`.
- **Configuración:** `backend/.env.example` suma `OPENAI_API_KEY`, `ANSWER_MODEL`, `FAKE_LLM`, `LANGSMITH_TRACING`, `LANGSMITH_API_KEY` y `LANGSMITH_PROJECT`.
- **Pruebas:** las del `/chat` esqueleto se reescriben (cambia el contrato provisional, no el de producto); todo con `FAKE_LLM`, así que el CI no necesita clave ni red.
- **Documentación:** apartado «Servidor» del README, `PATRON.md` y la fila B8 de `pasos-app.md`.
