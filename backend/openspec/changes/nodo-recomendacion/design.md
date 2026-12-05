# Design

## Context

Ver `proposal.md`. `SearchService.search(query, filters, limit)` (B18) devuelve `FabricMatch` con secciones. El camino de consulta es `DataQueryNode` + `ToolNode` en un ciclo; los demás nodos son `PlaceholderNode`. Con 20 telas y decenas de consultas reales, la relevancia se revisa a mano.

## Goals / Non-Goals

**Goals**
- Recomendar solo con lo que devuelve la búsqueda y con razones tomadas de las fichas.
- Decidir y medir la frontera consulta/recomendación.

**Non-Goals**
- Tarjetas y tabla (B20), contacto (B21), memoria (B23), reordenar con un modelo, negaciones en el motor de búsqueda.

## Decisions

**1. La negación la resuelve el modelo, no el motor.** La búsqueda seguirá devolviendo telas afines por significado; el prompt de recomendación manda formular la consulta en positivo («tela opaca, blackout»), leer cada ficha y descartar la que contradiga lo pedido. Alternativa descartada: parsear negaciones en SQL, frágil con lenguaje de cliente y fuera del alcance de «solo búsqueda».

**2. Tool `search_fabrics` con solo filtros booleanos y precio.** Los de uso y color dependen de valores del catálogo y uno mal escrito devuelve vacío (riesgo anotado en B18); el significado de la consulta ya los cubre. Se devuelve un máximo de 5 telas, con sus 2 primeras secciones, para acotar el contexto.

**3. Nodo y ciclo propios: `recommendation` ⇄ `recommendation_tools`.** El ciclo compartido con consulta mezclaría tools: consulta no debe ver la búsqueda ni recomendación el texto a SQL. Un `RecommendationNode` reutiliza la misma clase base del nodo con modelo, parametrizada por prompt; por eso `DataQueryNode` se generaliza a `ModelNode(model, system_prompt)` y se instancia dos veces. Las condiciones usan `tools_condition` con `path_map` hacia el ToolNode de cada ciclo.

**4. Frontera.** `consulta` = pide un dato (atributo explícito, tela nombrada, existencias, precio, medida). `recomendacion` = describe un uso o necesidad y pide qué conviene, aunque diga «¿qué telas sirven para…?». Se reescribe la sección «Cómo decidir» del classifier-prompt con esa regla y dos contraejemplos que no se copian al eval (el eval no repite ejemplos del prompt). Se agregan ~8 casos al eval, la mitad en la frontera, y se corre `uv run python -m app.assistant.classifier.evaluation` antes y después. El ejemplo del diccionario «¿Qué telas sirven para cortinas?» se cambia por «¿Qué telas impermeables tienen?» para no contradecir la regla.

**5. `recomendacion` sale de `PLACEHOLDER_INTENTS`** y de `placeholder_replies`; la política v6 trae `searching_status`. `recommendation-prompt.md` se carga como los demás en `behavior/reader.py` y `Behavior.recommendation_prompt`.

**6. Búsqueda caída:** la tool captura el error de búsqueda (nuevo `SearchUnavailable` ya existente en `search/errors.py` si aplica) y devuelve un texto «no disponible, no inventes», igual que la consulta del catálogo.

## Risks / Trade-offs

- **El modelo puede recomendar una tela descartable** → regla firme en el prompt y pruebas con un modelo falso que verifican que lo que ve incluye la ficha; la calidad real se revisa a mano con consultas de negación.
- **Cambiar la frontera mueve frases del eval** → se mide antes y después y se reportan ambos aciertos.
- **Dos ciclos de tools duplican algo de cableado** → aceptado, cada nodo conserva sus tools y su límite de rondas.

## Migration Plan

1. Behavior: prompt, política v6 y lector.
2. Tool y su registro; nodo y grafo.
3. Frontera: classifier-prompt, eval, seed, medición.
4. Pruebas, documentación y verificación con la base local.

Reversión: restaurar la respuesta fija en la política; no hay cambios de base.
