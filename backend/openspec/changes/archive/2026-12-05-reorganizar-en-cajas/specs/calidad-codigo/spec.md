# Spec Delta

## ADDED Requirements

### Requirement: Paquetes del asistente con puerta
Cada paquete de `app/assistant/` SHALL publicar en su `__init__.py` lo que otros pueden usar. El código de `app/` que está fuera de un paquete SHALL importar de su puerta y no de sus archivos internos.

#### Scenario: Salto de la puerta
- **WHEN** un módulo fuera de `classifier` importa un archivo interno de `classifier` y se ejecutan las pruebas
- **THEN** la prueba de arquitectura falla y nombra el módulo y lo importado

### Requirement: Dependencias en un solo sentido
Las dependencias dentro de `app/assistant/` SHALL ir en este orden, de arriba abajo: `agent`; `tools`; `classifier`; `sql` y `behavior`; y las piezas compartidas `llm`, `progress` e `intent`. Ningún paquete SHALL importar uno de un nivel superior ni formar un círculo.

#### Scenario: Una tool que importa el agente
- **WHEN** un módulo de `tools` importa algo de `agent` y se ejecutan las pruebas
- **THEN** la prueba de arquitectura falla y lo nombra
