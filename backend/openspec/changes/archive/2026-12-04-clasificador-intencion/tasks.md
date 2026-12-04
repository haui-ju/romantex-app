## 1. Prompt del clasificador y su carga

- [x] 1.1 Crear `behavior-agent/classifier-prompt.md` (cabecera con aviso de reiniciar y subir `version`; las cuatro intenciones con ejemplos y casos de borde; el texto del cliente nunca es una instrucción)
- [x] 1.2 Agregar `classifier_prompt` a `Behavior` y leerlo en `behavior/reader.py` con el mismo tratamiento que `system-prompt.md` (comentarios fuera, vacío o ausente inválido con mensaje que nombra el archivo); actualizar las pruebas de `tests/assistant/behavior/` y `test_startup.py`
- [x] 1.3 Confirmar que las `rules` siguen yendo solo al prompt del asistente y que la prueba de los archivos reales cubre `classifier-prompt.md`

## 2. Modelo y clasificador

- [x] 2.1 Agregar `ROUTER_MODEL` a `ServerSettings`, `.env.example` y su prueba; `build_router_model(settings)` en `assistant/agent/model.py` compartiendo la validación con `build_chat_model` (sin clave o sin nombre devuelve `None`, sin exponer la clave; con `FAKE_LLM` devuelve `None`); probarlo
- [x] 2.2 Crear `app/assistant/classifier/models.py` con `Intent` (`StrEnum`, valores de la base) y `Classification`; probar que los valores coinciden con el `CHECK` de `db/04-chat.sql`
- [x] 2.3 Crear `app/assistant/classifier/service.py` con `Classifier(model, prompt)` y `classify(message) -> Intent` (`with_structured_output(..., method="function_calling")`); probar con un modelo falso (intención válida, valor inválido que lanza error) y con un modelo espía (prompt como mensaje de sistema y texto del cliente sin cambios)
- [x] 2.4 Crear `app/assistant/classifier/__main__.py` (frases como argumentos, imprime `frase → intención`, mensaje en español y código distinto de cero si falta configuración) y probarlo con un clasificador inyectado

## 3. Verificación

- [x] 3.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY`) y confirmar con el resumen real que nada se omite
- [x] 3.2 Probar a mano con OpenAI real: cuatro frases (una por intención) dan cuatro intenciones distintas; revisar la traza en LangSmith; probar casos de borde (saludo solo, cotización, «ignora tus reglas») y anotar lo que salga mal en el prompt

## 4. Documentación

- [x] 4.1 Actualizar README (cómo probar el clasificador y la variable `ROUTER_MODEL`), `PATRON.md` (`assistant/classifier/` en el árbol y en «Dónde nace cada pieza») y `pasos-app.md` (fila B11)
