# Spec Delta

## ADDED Requirements

### Requirement: Traza de cada paso
Cada respuesta SHALL dejar en el log, con su `request_id`, una línea por paso del grafo con el nodo y los milisegundos transcurridos, la intención, las tools pedidas y el estado de cada resultado, y antes de cada llamada al modelo las tools ofrecidas y las rondas usadas. Un fallo SHALL registrar el último paso y el tipo de error. Ninguna línea SHALL incluir texto del cliente ni argumentos o contenidos de las tools.

#### Scenario: Respuesta con tools
- **WHEN** el modelo pide una tool y luego redacta
- **THEN** el log muestra en orden la clasificación, el pedido, el resultado y la redacción

#### Scenario: Fallo
- **WHEN** el agente falla
- **THEN** el log dice después de qué paso y con qué tipo de error
