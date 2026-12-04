## 1. Dependencias y configuración

- [x] 1.1 Añadir con `uv add` `langgraph`, `langchain-openai` y `langsmith`, y `langgraph-cli[inmem]` en el grupo `dev`; confirmar que `uv sync --frozen` sigue limpio
- [x] 1.2 Ampliar `core/settings.py` con `OPENAI_API_KEY`, `ANSWER_MODEL`, `FAKE_LLM`, `LANGSMITH_TRACING`, `LANGSMITH_API_KEY` y `LANGSMITH_PROJECT` (claves como `SecretStr`), añadirlas a `backend/.env.example` y probar defaults, entorno sobre archivo y que las claves no salen en `repr`

## 2. Agente

- [x] 2.1 Crear `app/agent/model.py` con `build_chat_model(settings)` (`FakeListChatModel` si hay `FAKE_LLM` con advertencia en el log, `ChatOpenAI` si hay clave y modelo, `None` si falta algo) y su prueba sin red
- [x] 2.2 Crear `app/agent/graph.py` con el grafo de un nodo (`START → answer → END`, mensaje de sistema corto) y probar con el modelo falso que responde por trozos y que no arrastra mensajes de ejecuciones anteriores
- [x] 2.3 Crear `app/core/tracing.py` con `configure_tracing(settings)` y probar que apagado no toca el entorno y encendido exporta las tres variables

## 3. Chat con streaming

- [x] 3.1 Crear `app/chat/sse.py` (eventos `texto`, `error` y `[DONE]`) y su prueba de formato
- [x] 3.2 Crear `app/chat/service.py` con `ChatService.stream(mensaje)` sobre `astream(stream_mode="messages")`, con el evento de error si el modelo falla, y probarlo con el modelo falso y con un modelo que lanza una excepción
- [x] 3.3 Reescribir `chat/router.py` y `chat/schemas.py`: `POST /chat` devuelve `StreamingResponse` SSE, 503 en español si el agente no está configurado, log sin el texto; conectar el agente en `main.py` (grafo en `app.state`, `configure_tracing` y la dependencia `get_chat_service`)
- [x] 3.4 Reescribir `tests/api/` del `/chat` (200 con `text/event-stream` y `[DONE]`, 422, 503, log sin el texto) con `FAKE_LLM` explícito; confirmar que el resto de `tests/api/` pasa sin cambios

## 4. LangGraph Studio

- [x] 4.1 Crear `backend/langgraph.json` y `app/agent/studio.py` (grafo a nivel de módulo desde `load_settings()`), y comprobar que `uv run langgraph dev` arranca y carga el grafo

## 5. Verificación y documentación

- [x] 5.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY` en el entorno) y confirmar con el resumen real que nada se omite y que ninguna prueba llama a OpenAI
- [x] 5.2 Probar a mano con `FAKE_LLM=true`: `uv run fastapi dev` y `curl -N` a `POST /chat` mostrando los eventos y el log sin el texto; si hay clave real, repetir con OpenAI y revisar la traza en LangSmith
- [x] 5.3 Actualizar el apartado «Servidor» del README (SSE, variables nuevas, `FAKE_LLM`, LangSmith y Studio), «Dónde nace cada pieza» y «Estado actual» de `PATRON.md`, y la fila B8 de `pasos-app.md`
