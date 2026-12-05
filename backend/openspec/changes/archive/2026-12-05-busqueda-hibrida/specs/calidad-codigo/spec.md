# Spec Delta

## MODIFIED Requirements

### Requirement: Dependencias en un solo sentido
Las dependencias dentro de `app/assistant/` SHALL ir en este orden, de arriba abajo: `agent`; `tools`; `classifier`; `sql`, `search` y `behavior`; y las piezas compartidas `llm`, `progress` e `intent`. Ningún paquete SHALL importar uno de un nivel superior ni formar un círculo.

#### Scenario: Una tool que importa el agente
- **WHEN** un módulo de `tools` importa algo de `agent` y se ejecutan las pruebas
- **THEN** la prueba de arquitectura falla y lo nombra
