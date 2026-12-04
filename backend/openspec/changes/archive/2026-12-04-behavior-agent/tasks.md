## 1. Archivos de comportamiento y su carga

- [x] 1.1 Crear `backend/behavior-agent/system-prompt.md` y `policy.yaml` con los valores iniciales (prompt de B8 ampliado, `max_message_chars: 1000`, reglas honestas con lo que el asistente puede hacer hoy y `messages.model_error`)
- [x] 1.2 Crear `app/behavior/models.py` (`Limits`, `Messages`, `Policy`, `Behavior`, con `extra="forbid"` y rangos) y `errors.py` (`InvalidBehavior`)
- [x] 1.3 Crear `app/behavior/reader.py` con `load_behavior(directory)` que valida los dos archivos y falla con un mensaje en español que nombra el archivo y el campo; probar válido, YAML inválido, clave desconocida, valor fuera de rango, archivo ausente y prompt vacío
- [x] 1.4 Crear `app/behavior/prompt.py` con `build_system_prompt(behavior)` y probar con y sin reglas y el orden

## 2. Usar la conducta en el agente y el chat

- [x] 2.1 Cambiar `agent/graph.py` para recibir el prompt (`build_graph(model, system_prompt)`), quitar `SYSTEM_PROMPT` y probar con un modelo espía que el mensaje de sistema es el compuesto
- [x] 2.2 Cargar la conducta en `create_app` (`app.state.behavior`, falla el arranque si es inválida) y en `agent/studio.py`, y probar que un `create_app` con archivos rotos no arranca
- [x] 2.3 Quitar `MODEL_ERROR_MESSAGE` de `chat/sse.py`; `ChatService` recibe el mensaje de `messages.model_error`; ajustar y probar el evento de error con el texto de la política
- [x] 2.4 En `chat/router.py` rechazar con 422 en español el mensaje que supere `limits.max_message_chars` antes de llamar al servicio; probar el límite, el caso exacto y que el modelo no se invoca

## 3. Verificación y documentación

- [x] 3.1 Probar que los archivos reales de `behavior-agent/` son válidos (prueba que carga la carpeta por defecto)
- [x] 3.2 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY` en el entorno) y confirmar con el resumen real que nada se omite
- [x] 3.3 Probar a mano: con `FAKE_LLM=true` y con OpenAI real, cambiar el `.md`, reiniciar y comprobar el cambio de tono; romper `policy.yaml` y ver que no arranca con un mensaje claro; revisar el prompt en LangSmith
- [x] 3.4 Actualizar el README (cómo cambiar el tono y que requiere reiniciar), `PATRON.md` (carpeta `behavior-agent/` y módulo `behavior/`) y la fila B9 de `pasos-app.md`

## 4. Versión del perfil

- [x] 4.1 Agregar `version` a `Policy` y a `policy.yaml`; probar válido, inválido (0, negativo, no entero) y ausente
- [x] 4.2 Registrar `profile_version` como metadato de la llamada al modelo en `build_graph` (también en `main.py` y `studio.py`) y probarlo con un modelo espía
- [x] 4.3 Verificar con OpenAI real, ejecutar la suite completa y actualizar README y `pasos-app.md` (la temperatura se probó y se descartó: el modelo actual la rechaza)
