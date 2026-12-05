# Tasks

## 1. Textos del router

- [x] 1.1 Agregar `understanding_status` y `placeholder_replies` (las cuatro intenciones) a `Messages` y a `policy.yaml`, con `version: 2`; probar que falta, texto vacío o intención desconocida impiden arrancar nombrando el campo, y actualizar las pruebas del comportamiento

## 2. Grafo

- [x] 2.1 Reemplazar el nodo `answer` por `classify` y los cuatro caminos, con el estado en su propio archivo, el aviso `Progress` y la versión del perfil como metadato; probar con un clasificador falso que cada intención recorre solo su nodo y responde su texto, que el aviso sale antes de clasificar, que un fallo no ejecuta ningún camino y que no hay memoria entre ejecuciones
- [x] 2.2 Crear `assistant/agent/factory.py` (`build_agent`) con el clasificador falso para `FAKE_LLM` y usarlo en `main.py` y `studio.py`; probar configurado, sin clave, sin `ROUTER_MODEL` (el log lo nombra y no expone la clave) y con `FAKE_LLM`

## 3. Chat

- [x] 3.1 Adaptar `ChatService` para emitir `data-status` y el texto de los nodos de respuesta; probar la secuencia completa de eventos, que nada del clasificador llega como texto y que su fallo produce `error`, `finish` con `error` y `[DONE]`; actualizar las pruebas de los endpoints

## 4. Documentación

- [x] 4.1 Poner `ROUTER_MODEL=gpt-6-luna` en `.env.example`; actualizar README (flujo con `data-status`, qué variables necesita el agente, respuestas provisionales) y `PATRON.md`; verificar que los comandos documentados corren tal como están escritos

## 5. Verificación

- [x] 5.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY`) y confirmar con el resumen real que nada se omite
- [ ] 5.2 Levantar el servidor con OpenAI real, enviar con `curl -N` una frase por intención y comprobar el aviso, la respuesta de cada camino y la traza en LangSmith; abrir el grafo en LangGraph Studio
- [x] 5.3 Actualizar la fila B13 de `pasos-app.md` y verificar que el estado coincide con `openspec list`

## Workflow follow-up

- Al archivar y sincronizar, corregir el `Purpose` de `agente-conversacional`, que hoy habla de un agente de un solo nodo.
