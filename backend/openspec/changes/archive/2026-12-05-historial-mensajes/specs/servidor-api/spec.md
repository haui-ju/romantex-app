## ADDED Requirements

### Requirement: Historial desde la base
`GET /conversations/1/messages` SHALL leer los mensajes de `chat.mensajes` en lugar de una lista fija; cualquier otro identificador de conversación SHALL seguir respondiendo 404.

#### Scenario: Otra conversación
- **WHEN** se hace `GET /conversations/2/messages`
- **THEN** responde 404

#### Scenario: Sin base
- **WHEN** el servidor arranca sin `DATABASE_URL_APP` y se hace `GET /conversations/1/messages`
- **THEN** responde 200 con `{"mensajes": []}`
