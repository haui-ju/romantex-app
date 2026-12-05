# Tasks

## 1. La tool

- [x] 1.1 Crear `app/assistant/tools/` con `units.py` (`meters_to_yards` con `@tool` y schema Pydantic) y `registry.py` (`TOOLS`); probar la conversión de 10 metros, el rechazo de 0, negativos y más de 100 000, y que cada tool registrada tiene nombre único y descripción

## 2. Política y prompts

- [x] 2.1 Limitar `placeholder_replies` a `recomendacion`, `contacto` y `fuera_de_tema`; actualizar `policy.yaml` (`version: 3`), `system-prompt.md` y `classifier-prompt.md`, y sumar frases de conversión a `evals/intent-cases.yaml`; probar que `consulta` en las respuestas fijas impide arrancar y que el archivo de frases sigue válido

## 3. El ciclo en el grafo

- [x] 3.1 Agregar `assistant/agent/data_query.py` y conectar `data_query ⇄ tools` con `ToolNode`, `tools_condition` y el límite de rondas; probar con un modelo falso que pide tools: con y sin tool, argumentos inválidos, tool desconocida, cuarta ronda y que el prompt llega como mensaje de sistema
- [x] 3.2 Adaptar el modelo falso a `bind_tools` y hacer que `build_agent` y `studio.py` usen `ANSWER_MODEL`; probar configurado, cada variable faltante (el log la nombra sin exponer la clave) y `FAKE_LLM`
- [x] 3.3 Probar en `ChatService` y en los endpoints que solo llega el texto que redacta el modelo (ni la petición ni el resultado de la tool) y que superar el límite produce `error`

## 4. Documentación

- [x] 4.1 Actualizar README (variables, qué responde cada camino, cómo agregar una tool) y `PATRON.md` (`assistant/tools/`); verificar que los comandos documentados corren tal como están escritos

## 5. Verificación

- [x] 5.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY`) y confirmar con el resumen real que nada se omite
- [x] 5.2 Con OpenAI real: correr la evaluación del clasificador, enviar con `curl -N` una conversión y una consulta sin conversión, y comprobar en LangSmith que la tool se llamó solo en la primera
- [x] 5.3 Actualizar la fila B14 de `pasos-app.md` y verificar que el estado coincide con `openspec list`
