# recomendacion-telas Specification

## Purpose
Sugerir telas según la necesidad del cliente a partir de las fichas del catálogo, sin inventar productos.

## Requirements

### Requirement: Tool de búsqueda de fichas
El sistema SHALL ofrecer al modelo la tool `search_fabrics`, que recibe la necesidad en lenguaje natural y filtros opcionales (`pet_friendly`, `outdoor`, `stain_resistant`, `water_repellent`, `max_price`) validados con Pydantic, llama al servicio de búsqueda y devuelve un texto con cada tela: nombre, secciones más cercanas y posición. No SHALL exponer filtros de uso ni color, porque un valor mal escrito devolvería vacío.

#### Scenario: Búsqueda con filtro
- **WHEN** el modelo pide `search_fabrics` con `pet_friendly=true`
- **THEN** el servicio recibe ese filtro y el resultado trae solo telas que lo cumplen

#### Scenario: Sin resultados
- **WHEN** la búsqueda no devuelve telas
- **THEN** la tool devuelve un texto que dice que no hay telas que cumplan y que no se invente ninguna

#### Scenario: Búsqueda no disponible
- **WHEN** la búsqueda falla por la base o por OpenAI
- **THEN** la tool devuelve un texto que indica que no está disponible y que no se inventen datos, sin propagar la excepción

### Requirement: Recomendación con las fichas como contexto
El camino de recomendación SHALL llamar a `ANSWER_MODEL` con `recommendation-prompt.md` y las tools de búsqueda y acciones. El modelo SHALL leer las fichas devueltas, descartar las que contradigan lo pedido (por ejemplo, una negación) y recomendar con la razón de cada una tomada de la ficha. SHALL recomendar solo telas devueltas por la búsqueda.

#### Scenario: Recomendación con razones
- **WHEN** un mensaje «tela para sofá, tengo gatos» se clasifica como `recomendacion`
- **THEN** el modelo pide la búsqueda con `pet_friendly=true` y su respuesta nombra telas de las fichas con su razón

#### Scenario: Negación descartada
- **WHEN** la búsqueda devuelve una tela que deja pasar la luz para una petición «que no deje pasar la luz»
- **THEN** el prompt instruye descartarla y la respuesta no la recomienda

#### Scenario: Sin búsqueda configurada
- **WHEN** falta la configuración de la búsqueda
- **THEN** el modelo no recibe `search_fabrics` y responde que no puede sugerir telas ahora, sin inventar
