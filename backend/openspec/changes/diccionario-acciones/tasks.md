# Tasks

## 1. El diccionario

- [ ] 1.1 Crear `behavior/actions.py` y `behavior-agent/actions.yaml` (`recommend_fabric`, `convert_to_yards`), leerlo en `behavior/reader.py` y agregarlo a `Behavior`; probar el archivo real y que ausente, id repetido, clave desconocida o marcador sin declarar impiden arrancar nombrando el archivo

## 2. La tool

- [ ] 2.1 Crear `tools/actions.py` (`build_show_actions`) y cambiar el registro a `build_tools(behavior)`; probar botón con y sin parámetro, id inventado, parámetros faltantes, sobrantes e inválidos, el resumen que ve el modelo, el log y que la descripción lista las acciones

## 3. El flujo

- [ ] 3.1 Hacer que `ChatService` junte los botones y emita `data-actions` tras el texto; probar el orden de eventos, sin repetidos, máximo 3, todo descartado y respuesta fallida
- [ ] 3.2 Actualizar `system-prompt.md` y `version: 4` en `policy.yaml`; probar que los archivos reales son válidos y que `FAKE_LLM` sigue respondiendo sin botones

## 4. Documentación

- [ ] 4.1 Actualizar README (ejemplo de `data-actions`, cómo agregar una acción) y `PATRON.md`; verificar que los comandos documentados corren tal como están escritos

## 5. Verificación

- [ ] 5.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY`) y confirmar con el resumen real que nada se omite
- [ ] 5.2 Con OpenAI real, enviar con `curl -N` una conversión y una pregunta abierta, comprobar los `data-actions` y la llamada a `show_actions` en LangSmith
- [ ] 5.3 Actualizar la fila B15 de `pasos-app.md` y verificar que el estado coincide con `openspec list`
