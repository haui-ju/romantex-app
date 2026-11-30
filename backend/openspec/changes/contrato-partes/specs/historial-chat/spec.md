# Spec Delta

## Purpose
Lectura del historial del chat de ROMANTEX en el mismo formato `message.parts` que produce el stream, para que el frontend lo cargue como mensajes iniciales, y reglas de qué partes se guardan.

## ADDED Requirements

### Requirement: Mensajes guardados en formato message.parts
Al terminar cada respuesta, el backend SHALL guardar el mensaje del usuario y el del asistente con sus partes en el orden del stream. Las partes de texto SHALL guardarse unidas como `{"type": "text", "text": "<texto completo>"}`, una por cada `id` de texto. Las partes de datos no transitorias SHALL guardarse como `{"type": "data-<nombre>", "id": "<id>", "data": {…}}`. Las partes transitorias (`data-status`) y los eventos de control (`start`, pasos, `finish`, `error`) no SHALL guardarse.

#### Scenario: Respuesta con texto y tarjetas
- **WHEN** termina una respuesta con dos `text-delta` y una parte `data-product_cards`
- **THEN** se guarda un mensaje con dos partes: un `text` con el texto completo y la `data-product_cards` con su `id` y su `data`

#### Scenario: Respuesta interrumpida
- **WHEN** el stream termina con un evento `error`
- **THEN** se guardan las partes que ya se habían enviado, y el `errorText` no se guarda como parte

### Requirement: Lectura del historial
`GET /conversations/1/messages` SHALL devolver `200` con un arreglo JSON de mensajes `{"id", "role", "parts", "createdAt"}` ordenados del más antiguo al más reciente, listo para pasarse a `useChat` como mensajes iniciales. `parts` SHALL ser exactamente lo guardado.

#### Scenario: Recarga de la página
- **WHEN** el frontend abre la página y pide el historial
- **THEN** recibe los mensajes en orden y, al pintarlos, las tarjetas y los botones se ven igual que cuando llegaron por el stream

#### Scenario: Conversación sin mensajes
- **WHEN** todavía no hay mensajes
- **THEN** la respuesta es `200` con `[]`

### Requirement: Rol traducido al formato del AI SDK
La base guarda el rol en español (`usuario`, `asistente`, según db.md). Al leer, la API SHALL traducirlo a `user` y `assistant`. Al guardar, SHALL hacer la traducción inversa. Ningún otro valor de rol SHALL salir de la API.

#### Scenario: Rol en la respuesta
- **WHEN** se lee un mensaje guardado con `rol = 'asistente'`
- **THEN** la API lo devuelve con `"role": "assistant"`

### Requirement: Solo la conversación 1
Mientras no haya usuarios, la API SHALL exponer solo la conversación `1`. Un id de conversación distinto SHALL responder `404` con `{"error": "conversación no encontrada"}`.

#### Scenario: Otra conversación
- **WHEN** se pide `GET /conversations/2/messages`
- **THEN** la respuesta es `404`
