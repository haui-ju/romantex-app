# memoria-largo-plazo Specification

## Purpose
Recordar lo que el cliente declaró de sí mismo más allá de una conversación, guardado en la base y buscable por significado.

## Requirements

### Requirement: Las preferencias sobreviven entre conversaciones
Con la base y `EMBEDDING_MODEL` configurados, las preferencias extraídas SHALL guardarse en el Store del cliente, sin repetidos, con a lo sumo 10 y saliendo las más viejas. SHALL estar disponibles en cualquier hilo.

#### Scenario: Otra conversación
- **WHEN** el cliente dice «tengo gatos» en un hilo y pregunta en otro
- **THEN** el modelo del segundo hilo recibe esa preferencia como dato

#### Scenario: Repetida
- **WHEN** declara dos veces lo mismo con distinta mayúscula
- **THEN** queda guardada una sola vez

### Requirement: Leer antes de responder
Antes de los caminos de consulta y recomendación, el agente SHALL buscar en el Store las preferencias con el mensaje del cliente, una sola vez por mensaje. Los demás caminos SHALL NOT leerlas.

#### Scenario: Respuesta con tools
- **WHEN** el modelo da varias rondas de tools
- **THEN** el Store se consulta una sola vez

### Requirement: La memoria no rompe el chat
Si leer o guardar en el Store falla, la respuesta SHALL entregarse igual y la falla SHALL registrarse sin el texto del cliente. Sin base, sin `EMBEDDING_MODEL` o con `FAKE_LLM` no hay Store.

#### Scenario: Store caído
- **WHEN** la lectura falla
- **THEN** el modelo responde sin preferencias y el flujo termina con `finish` de razón `stop`

### Requirement: Tablas creadas por la carga
El paso `checkpointer` de la carga SHALL crear también las tablas del Store en `chat` con el usuario `carga`, y `app` SHALL poder leerlas y escribirlas. Ejecutarlo de nuevo SHALL NOT fallar.

#### Scenario: Base recién creada
- **WHEN** se ejecuta `checkpointer` dos veces
- **THEN** existen `chat.store` y `chat.store_vectors` y no hay error
