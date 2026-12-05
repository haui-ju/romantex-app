# Spec Delta

## MODIFIED Requirements

### Requirement: Guardar el mensaje del cliente y la respuesta
Con `DATABASE_URL_APP` configurado, `POST /chat` SHALL guardar en `chat.mensajes` (conversación 1) el mensaje del cliente antes de ejecutar el agente, y al terminar un mensaje `asistente` con las partes en el orden en que se muestran, sin avisos de avance. Si la respuesta falla, el mensaje `asistente` SHALL llevar el texto que alcanzó a salir y el mensaje de error de la política.

#### Scenario: Respuesta con tarjetas
- **WHEN** el cliente pregunta y el asistente responde con texto, tarjetas y botones
- **THEN** quedan dos filas: el mensaje del cliente y uno del asistente con partes `text`, `data-product_cards` y `data-actions`, sin `data-status`

#### Scenario: Respuesta fallida
- **WHEN** el agente falla a mitad de la respuesta
- **THEN** queda el mensaje del cliente y uno del asistente con el texto parcial y el mensaje de error

#### Scenario: Mensaje rechazado
- **WHEN** la moderación o el clasificador rechazan el mensaje
- **THEN** se guardan el mensaje del cliente y el texto fijo, porque es lo que el cliente vio
