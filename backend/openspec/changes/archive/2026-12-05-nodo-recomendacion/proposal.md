## Why

El camino de recomendación responde un texto de relleno. B18 ya entrega la búsqueda híbrida en las fichas: falta el nodo que la use y redacte con las fichas como contexto (RAG). Además hay dos huecos que se anotaron al medir: la frontera entre consulta y recomendación es ambigua en preguntas por uso («¿Qué telas sirven para cortinas?»), y la búsqueda no entiende negaciones («que no dejen pasar la luz»).

## What Changes

- Nodo `recommendation` con su propio camino en el grafo: el modelo pide la tool `search_fabrics`, lee las fichas devueltas, descarta las que no encajan (negaciones incluidas) y redacta con razones.
- Tool `search_fabrics` en `tools/` sobre `SearchService`: recibe la necesidad en positivo y filtros exactos (`pet_friendly`, `outdoor`, `stain_resistant`, `water_repellent`, `max_price`) y devuelve las fichas como texto para el modelo.
- Nuevo dato `behavior-agent/recommendation-prompt.md` y aviso de avance `searching_status` en la política; `recomendacion` deja de tener respuesta fija.
- **Frontera consulta/recomendación decidida:** consulta es pedir un dato del catálogo (atributo explícito, tela nombrada, medida); recomendación es describir un uso o necesidad y pedir qué tela conviene, aunque se formule «¿qué telas sirven para…?». Se ajusta `classifier-prompt.md`, se suman casos a `evals/intent-cases.yaml` y se vuelve a medir.
- El ejemplo del diccionario de datos «¿Qué telas sirven para cortinas?» deja de ser de consulta (se cambia por una pregunta por atributo).
- Versión del perfil 5 → 6.

## Capabilities

### New Capabilities
- `recomendacion-telas`: la tool de búsqueda de fichas y el comportamiento del nodo de recomendación.

### Modified Capabilities
- `agente-conversacional`: bifurcación y camino de recomendación con modelo; la respuesta fija queda solo para contacto y fuera de tema.
- `comportamiento-agente`: prompt de recomendación y aviso de búsqueda como datos; textos fijos solo para contacto y fuera de tema.
- `clasificador-intencion`: la frontera consulta/recomendación por uso.
- `herramientas-agente`: `search_fabrics` en el registro, solo si la búsqueda está configurada.

## Impact

- Código: `app/assistant/agent/` (nodo y grafo), `tools/` (nueva tool), `behavior/` (modelo y lector), `search/` sin cambios de lógica.
- Datos: `behavior-agent/` (prompt nuevo, política v6, classifier-prompt), `evals/intent-cases.yaml`, `db/seed/diccionario-datos.sql`.
- Sin cambios de base ni de contrato del frontend (tarjetas y tabla llegan en B20).
- Fuera de alcance: tarjetas de producto, acciones nuevas, reordenar con un modelo, extraer filtros del texto por otro paso y memoria.
