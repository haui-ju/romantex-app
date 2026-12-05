## ADDED Requirements

### Requirement: Una tool por archivo con prefijo
Cada tool del modelo SHALL vivir en su propio archivo de `assistant/tools/`, con el mismo nombre que ve el modelo, y la función que lo construye SHALL llamarse con el prefijo `tool_` (por ejemplo `tool_show_product_cards`). Solo `registry.py` SHALL importar las tools. La lógica de un servicio (texto a SQL, búsqueda, variantes) SHALL vivir en su propia caja, no dentro de `tools/`.

#### Scenario: Tool nueva
- **WHEN** se agrega una tool
- **THEN** tiene su archivo `tools/<nombre>.py`, su función `tool_<nombre>` y una línea en `registry.py`

#### Scenario: Registro como único importador
- **WHEN** se revisan los imports del asistente
- **THEN** ningún módulo fuera de `tools/` importa un archivo de tool y solo `registry.py` importa los archivos de `tools/`

### Requirement: Lo repetido de las tools en un solo lugar
El aviso de avance y la protección contra el fallo de un servicio (registrar y devolver un texto para el modelo sin propagar la excepción) SHALL estar en `tools/base.py` y no repetirse en cada tool. El comportamiento observable de cada tool SHALL ser el mismo que antes.

#### Scenario: Servicio caído
- **WHEN** el servicio de una tool falla con su error propio
- **THEN** la tool devuelve su texto de «no disponible» y no propaga la excepción

### Requirement: Nodos solo para conectar
`graph.py` SHALL limitarse a conectar nodos importados; el ciclo modelo ⇄ tools SHALL construirse con `node_tool_cycle` desde `agent/nodes/`. Cada clase de nodo SHALL vivir en su archivo y terminar en `Node`; los ayudantes de grafo SHALL empezar por `node_`.

#### Scenario: Grafo sin lógica
- **WHEN** se lee `graph.py`
- **THEN** no define clases ni helpers de ciclo, solo importa y conecta
