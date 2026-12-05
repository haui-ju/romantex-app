## ADDED Requirements

### Requirement: Camino rechazado por moderación
Con la moderación configurada, un mensaje marcado SHALL seguir el camino `moderated` en lugar de los cuatro caminos de intención, y el flujo SHALL entregar su texto con el mismo formato que el de los demás caminos.

#### Scenario: Texto del camino rechazado
- **WHEN** un mensaje marcado llega al agente
- **THEN** el texto del flujo es `moderated_reply` y no se ejecuta `classify`
