# Tasks

## 1. La búsqueda

- [x] 1.1 Mover la creación de embeddings a `llm.build_embeddings` y usarla en el catálogo; las pruebas existentes pasan
- [x] 1.2 Crear `assistant/search/` (`models`, `errors`, `repository`) y sumarla a la prueba de arquitectura; probar en integración orden por significado, por palabras, combinación RRF, límite, sin repetidos y fichas sin vector
- [x] 1.3 Probar en integración cada filtro, color y precio en la misma variante, variantes no activas y sin resultados

## 2. Servicio y comando

- [x] 2.1 Crear `service.py` y `factory.py` con su puerta; probar configuración faltante (la nombra sin valores) y base caída sin contraseña
- [x] 2.2 Crear `__main__.py` con los filtros como opciones; probarlo con un servicio inyectado

## 3. Documentación y verificación

- [x] 3.1 Actualizar README y `PATRON.md`; verificar que el comando documentado corre
- [x] 3.2 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY`)
- [x] 3.3 Con la base local y OpenAI real, probar al menos cuatro consultas con y sin filtros y entregar los resultados
- [x] 3.4 Crear el apunte `../../../temp/b18-busqueda-hibrida.md` y actualizar `pasos-app.md`
