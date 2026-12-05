# historial-mensajes Specification

## Purpose
TBD - created by archiving change historial-mensajes. Update Purpose after archive.

## Requirements

### Requirement: Guardar el mensaje del cliente y la respuesta
Con `DATABASE_URL_APP` configurado, `POST /chat` SHALL guardar en `chat.mensajes` (conversación 1) el mensaje del cliente con rol `usuario` y una parte de texto, antes de ejecutar el agente. Al terminar la respuesta sin error SHALL guardar un mensaje con rol `asistente` cuyas partes sean, en el orden en que se muestran, el texto (si lo hay), las tarjetas, la tabla, el contacto y los botones. Los avisos de avance SHALL no guardarse. Si la respuesta falla, SHALL no guardarse ninguna respuesta.

#### Scenario: Respuesta con tarjetas
- **WHEN** el cliente pregunta y el asistente responde con texto, tarjetas y botones
- **THEN** quedan dos filas: el mensaje del cliente y uno del asistente con partes `text`, `data-product_cards` y `data-actions`, sin `data-status`

#### Scenario: Respuesta fallida
- **WHEN** el agente falla a mitad de la respuesta
- **THEN** queda el mensaje del cliente y ninguno del asistente

#### Scenario: Mensaje rechazado
- **WHEN** la moderación o el clasificador rechazan el mensaje
- **THEN** se guardan el mensaje del cliente y el texto fijo, porque es lo que el cliente vio

### Requirement: Guardar no rompe el chat
Si guardar en la base falla, `POST /chat` SHALL seguir entregando la respuesta y SHALL registrar el fallo sin el texto del cliente ni los datos de conexión.

#### Scenario: Base caída al guardar
- **WHEN** la base no responde al guardar el mensaje
- **THEN** el flujo responde igual, termina con `finish` y el log registra el fallo sin la contraseña

### Requirement: Leer el historial en el formato de useChat
`GET /conversations/1/messages` SHALL devolver `{"mensajes": [...]}` con los últimos 100 mensajes de la conversación, del más viejo al más nuevo. Cada uno SHALL tener `id` (texto), `role` (`user` o `assistant`) y `parts` (las partes guardadas, válidas según el contrato). Sin `DATABASE_URL_APP` SHALL devolver la lista vacía.

#### Scenario: Recargar la página
- **WHEN** hubo dos intercambios y se pide el historial
- **THEN** llegan cuatro mensajes en orden, alternando `user` y `assistant`, con las partes tal como se enviaron

#### Scenario: Más de 100 mensajes
- **WHEN** hay 120 mensajes guardados
- **THEN** llegan los 100 más recientes, en orden cronológico
