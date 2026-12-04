## Context

- B7 dejó `chat/router.py` con `POST /chat` que devuelve una respuesta fija (`FIXED_REPLY`), `core/settings.py` con `CORS_ORIGIN` y `LOG_LEVEL`, y `create_app(settings)` en `main.py`. `PATRON.md` fija `router.py`, `schemas.py`, `service.py` por tema.
- `backend/.env` ya tiene `OPENAI_API_KEY` y `EMBEDDING_MODEL` para el loader; `infra/local/.env.example` define `ROUTER_MODEL`, `SQL_MODEL` y `ANSWER_MODEL`.
- Ya están instalados `langgraph-checkpoint-postgres` y `openai`; no están `langgraph`, `langchain-openai` ni `langsmith` como dependencias directas.
- El proyecto exige que el CI nunca llame a OpenAI (`solucion.md` §13) y que el servidor arranque sin clave (spec `servidor-api`).
- pydantic-settings lee `.env` pero no exporta las variables a `os.environ`; el SDK de LangSmith y `langgraph dev` sí leen del entorno.

## Goals / Non-Goals

**Goals:**
- El grafo más pequeño que responde, con cada pieza (modelo, grafo, streaming, trazas) en su archivo.
- Probable por tres vías: `curl -N`, LangSmith y LangGraph Studio; y con pruebas automáticas sin red.

**Non-Goals:** personalidad (B9), contrato formal (B10), router, tools, memoria, historial, caché y reintentos, otros modelos, esfuerzo de razonamiento.

## Decisions

**1. Estructura (según `PATRON.md`).**
```
app/agent/model.py     # build_chat_model(settings): ChatOpenAI o el modelo falso
app/agent/graph.py     # build_graph(model) -> grafo compilado de un nodo
app/chat/service.py    # ChatService: ejecuta el grafo y produce los trozos
app/chat/sse.py        # formato de los eventos SSE (texto, error, [DONE])
app/chat/router.py     # HTTP: valida, llama al servicio, devuelve StreamingResponse
app/core/tracing.py    # configure_tracing(settings): exporta las variables de LangSmith
langgraph.json         # grafo para LangGraph Studio
```
El estado es el `MessagesState` de LangGraph; no se declara un estado propio.

**2. Un nodo, sin memoria.** `START → answer → END`. El nodo llama a `model.ainvoke` con un mensaje de sistema corto y el mensaje del usuario. El mensaje de sistema vive en el código hasta B9, que lo pasa a `behavior-agent/`. Sin checkpointer: cada ejecución parte vacía.

**3. Streaming con `astream(stream_mode="messages")`.** Devuelve los trozos del modelo mientras se generan, y es el modo que LangSmith y Studio muestran. `ChatService.stream(message)` es un generador asíncrono de textos; solo toma los trozos del nodo `answer`. Alternativa descartada: `astream_events`, más ruidoso y sin ventaja para un nodo.

**4. SSE a mano, mínimo.** `StreamingResponse(..., media_type="text/event-stream")` con eventos `data: <json>\n\n`: `{"texto": ...}` por trozo, `{"error": ...}` si el modelo lanza una excepción tras empezar, y `[DONE]` al final. Cabeceras `Cache-Control: no-cache` y `X-Accel-Buffering: no`. `sse.py` solo formatea; B10 lo reemplaza por el UI Message Stream Protocol. Se descartó `sse-starlette` para no sumar una dependencia a algo provisional.

**5. Errores del modelo.** Antes de abrir el flujo, si no hay agente → 503 (decisión 7). Una vez abierto el flujo el código de estado ya es 200, así que un fallo se comunica con el evento `error` (mensaje genérico en español, sin detalle del proveedor) y el cierre `[DONE]`; la excepción real va al log. Los reintentos son de B26.

**6. Configuración.** `ServerSettings` suma `openai_api_key`, `answer_model`, `fake_llm` (bool, por defecto `False`), `langsmith_tracing` (bool), `langsmith_api_key` y `langsmith_project`, todos con alias del nombre de la variable y valores vacíos por defecto. Un `SecretStr` protege las claves en logs y `repr`. `.env.example` suma las seis claves.

**7. Agente disponible o no.** `build_chat_model(settings)` devuelve `None` si no hay `fake_llm` ni (`openai_api_key` y `answer_model`); `create_app` construye el grafo solo si hay modelo y lo guarda en `app.state.agent`, escribiendo en el log la causa. Una dependencia de FastAPI (`get_chat_service`) lo lee y lanza `HTTPException(503)` si es `None`; en las pruebas se sustituye con `dependency_overrides` o con la configuración. Así B7 sigue cumpliéndose (arranca sin clave).

**8. `FAKE_LLM`.** `FakeListChatModel(responses=[FIXED_TEXT])` de `langchain_core`, que emite el texto por trozos y no usa red. Un `warning` al arrancar dice que el modelo es falso. Las pruebas pasan `fake_llm=True` explícito en `ServerSettings(...)`, no dependen del entorno de quien las ejecute. Alternativa descartada: un mock con `monkeypatch`, que no probaría el streaming real del grafo.

**9. LangSmith.** `configure_tracing(settings)` en `create_app`: si `langsmith_tracing` y hay clave, exporta `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY` y `LANGSMITH_PROJECT` a `os.environ` (el SDK los lee de ahí); si no, no toca nada. Se llama una vez al arrancar. Alternativa descartada: pasar un `LangChainTracer` en cada llamada, más código para el mismo efecto.

**10. LangGraph Studio.** `langgraph.json` con `"graphs": {"agent": "./app/agent/studio.py:graph"}` y `"env": ".env"`. Un `app/agent/studio.py` mínimo construye el grafo con `load_settings()` (Studio lo importa a nivel de módulo); si el agente no está configurado falla con un mensaje claro. `langgraph-cli[inmem]` va en el grupo `dev`. Studio abre su interfaz web de LangSmith, que requiere una cuenta; se documenta.

**11. Dependencias.** `langgraph`, `langchain-openai` y `langsmith` (producción) y `langgraph-cli[inmem]` (dev), con `uv add`. `langchain-core` entra transitivamente.

**12. Pruebas** (todas con `FAKE_LLM`): grafo (devuelve el texto fijo por trozos y no incluye mensajes previos), servicio, SSE (`texto`, `error`, `[DONE]` y formato), router (200 con `text/event-stream`, 422, 503 sin configurar, log sin el texto), ajustes nuevos, `build_chat_model` (falso, real si hay clave y modelo, `None` si falta algo, sin llamar a la red) y `configure_tracing` (no toca el entorno apagado; exporta encendido). Las pruebas del `/chat` esqueleto de B7 se reescriben.

## Risks / Trade-offs

- **Formato SSE provisional** → se declara; B10 lo reemplaza y el frontend aún no existe.
- **Fallo del modelo ya con 200** → evento `error` y registro en el log; es la limitación normal del SSE.
- **Variables de LangSmith en `os.environ`** → solo se exportan si el usuario las pidió; no se registran.
- **`FakeListChatModel` y los trozos** → emite por caracteres; el comportamiento real (trozos de tokens) se comprueba a mano con OpenAI.
- **Costo real** → la prueba manual consume créditos de OpenAI (centavos); el CI no.
- **Nombres de modelo ficticios del plan (`gpt-6-luna`)** → la clave y el nombre los pone el usuario en `.env`; el código no los fija.
- **Studio requiere cuenta de LangSmith** → solo desarrollo; opcional.

## Migration Plan

1. Dependencias y configuración (`settings`, `.env.example`).
2. `agent/` (modelo y grafo) con sus pruebas.
3. `chat/` (servicio, SSE, router) con sus pruebas; `main.py` y tracing.
4. `langgraph.json` y `studio.py`.
5. Verificación completa; prueba manual con `curl -N`, LangSmith y Studio (con tu clave).
6. README, `PATRON.md` y `pasos-app.md`.

Reversión: volver al esqueleto de B7 y quitar `app/agent/`, `langgraph.json` y las dependencias; no hay datos ni esquema que deshacer.

## Open Questions

Ninguna. Supuestos registrados: `ANSWER_MODEL` es el modelo de este nodo; el esfuerzo de razonamiento mínimo de `solucion.md` §9 se decide en el change que use un modelo real verificado, no aquí; el formato de los eventos es provisional.
