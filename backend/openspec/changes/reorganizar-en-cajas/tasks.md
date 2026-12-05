# Tasks

## 1. Reglas y piezas compartidas

- [x] 1.1 Crear `tests/test_architecture.py` (puertas y niveles) y probarlo con ejemplos que rompen cada regla; comprobar que señala los problemas actuales
- [x] 1.2 Mover `llm.py`, `progress.py` e `intent.py`, y ajustar imports y pruebas; comprobar que los tres círculos desaparecen

## 2. Cajas

- [x] 2.1 Separar los nodos en `agent/nodes/` dejando `graph.py` solo con conexiones; verificar que las pruebas del grafo pasan sin cambiar sus aserciones
- [x] 2.2 Crear `tools/catalog/` con la tool, el texto a SQL y su evaluación, y mover sus pruebas; ejecutar sus dos comandos
- [x] 2.3 Escribir las puertas de `agent`, `classifier`, `tools`, `catalog`, `sql` y `behavior`, y usar solo puertas desde fuera, incluida `api/`; la prueba de arquitectura debe pasar

## 3. Documentación

- [x] 3.1 Actualizar README y `PATRON.md` (árbol, puertas, niveles); verificar que cada comando documentado corre
- [x] 3.2 Escribir `../../../temp/estructura.md` («quiero tocar X → voy a este archivo» y el recorrido de un mensaje) y corregir los enlaces de los apuntes de `temp/`, comprobando que ninguno queda roto

## 4. Verificación

- [x] 4.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY`) y comparar el total con las 436 pruebas anteriores más las nuevas
- [x] 4.2 Con OpenAI real: las dos evaluaciones (42/42 y 22/22 antes del cambio), preguntar por `POST /chat` y cargar el grafo con `langgraph dev`
- [x] 4.3 Actualizar `pasos-app.md` y verificar que el estado coincide con `openspec list`
