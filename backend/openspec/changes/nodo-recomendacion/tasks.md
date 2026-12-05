## 1. Comportamiento como dato

- [ ] 1.1 Crear `behavior-agent/recommendation-prompt.md` (formular en positivo, leer fichas, descartar negaciones, solo telas devueltas, razón por tela, una pregunta si falta contexto)
- [ ] 1.2 `policy.yaml`: versión 6, `searching_status`, quitar `recomendacion` de `placeholder_replies`
- [ ] 1.3 `behavior/`: `Behavior.recommendation_prompt`, `Messages.searching_status` y `PLACEHOLDER_INTENTS` sin recomendación; lector y errores nombran el archivo

## 2. Tool y nodo

- [ ] 2.1 `tools/search/`: modelo de entrada Pydantic, texto de salida y `build_search_fabrics` con aviso de avance y manejo de error
- [ ] 2.2 Registro: `build_tools` separa las tools de consulta y las de recomendación; la búsqueda solo si está configurada
- [ ] 2.3 Generalizar `DataQueryNode` en un nodo con modelo y prompt, instanciado para consulta y recomendación
- [ ] 2.4 `graph.py` y `factory.py`: nodo `recommendation` con su ciclo, `build_search` en la fábrica; Studio incluido

## 3. Frontera consulta/recomendación

- [ ] 3.1 Medir el eval actual y anotar el acierto
- [ ] 3.2 Reescribir «Cómo decidir» en `classifier-prompt.md`; subir la versión ya hecha en 1.2
- [ ] 3.3 Agregar ~8 casos a `evals/intent-cases.yaml` (frontera) y cambiar el ejemplo del diccionario en `db/seed/diccionario-datos.sql`
- [ ] 3.4 Volver a medir y anotar el acierto antes/después

## 4. Pruebas y cierre

- [ ] 4.1 Pruebas: tool (filtros, vacío, caída), registro, grafo (camino, tools separadas, aviso), behavior (archivo ausente, recomendación con respuesta fija rechazada)
- [ ] 4.2 Prueba de arquitectura y `PATRON.md`/README actualizados
- [ ] 4.3 Suite completa en verde (resumen real) y verificación manual con la base local: «tela para sofá, tengo gatos» y «cortinas que no dejen pasar la luz»
