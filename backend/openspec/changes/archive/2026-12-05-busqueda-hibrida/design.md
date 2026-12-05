# Design

## Context

Ver `proposal.md`. `rag.fragmentos` tiene `embedding` (HNSW, puede estar vacío) y `tsv` (`spanish`, GIN); unas 20 telas con 4 secciones. `app` lee `negocio` y `rag`. La consulta al catálogo ya crea embeddings en su `factory.py`.

## Goals / Non-Goals

**Goals**
- Una pieza que B19 use sin conocer el SQL.
- Resultados explicables: se ve el puesto en cada búsqueda.

**Non-Goals**
- Reordenar con un modelo, extraer filtros del texto, caché, pool y medir relevancia.

## Decisions

**1. Caja `app/assistant/search/`** al nivel de `sql`: `models.py`, `errors.py`, `repository.py` (una consulta SQL), `service.py`, `factory.py` y `__main__.py`. Alternativa descartada: dentro de `tools/`, porque B19 la usará desde un nodo y no es el modelo quien la pide.

**2. Una sola consulta SQL con CTE:** telas que pasan los filtros → fragmentos con vector → puesto por significado → puesto por palabras → RRF. Los valores van como parámetros; el SQL es fijo.

**3. El puesto es de la tela,** según su mejor sección en cada búsqueda. Alternativa descartada: ordenar fragmentos y sumar, que premiaría a la tela con más secciones coincidentes.

**4. Palabras con «o»:** `plainto_tsquery` exige todas; sus términos se unen con `|`. Con frases de cliente, exigir todas casi nunca devuelve algo.

**5. RRF con `k = 60`,** el valor habitual: combina puestos sin comparar puntajes de naturaleza distinta.

**6. Sin índice aproximado de por medio:** se calcula la distancia mínima por tela sobre las filas filtradas. Con decenas de telas es exacto e instantáneo.

**7. `llm.build_embeddings(settings)`** crea el cliente para la búsqueda y el catálogo.

## Risks / Trade-offs

- **Palabras muy comunes acercan telas poco relevantes** → RRF las pondera por puesto y el significado compensa.
- **El orden por significado siempre devuelve algo,** aunque la consulta no sea de telas → el router filtra antes (B13) y B19 decide qué mostrar.
- **Filtro de uso o color mal escrito devuelve vacío** → B19 tomará los valores del catálogo.
- **No hay medida de relevancia** → se revisan consultas reales a mano; una evaluación se plantea con B19.

## Migration Plan

1. Embeddings compartidos y caja nueva con su SQL.
2. Servicio, comando y documentación.
3. Verificación con la base local.

Reversión: borrar la caja; no hay cambios de base.
