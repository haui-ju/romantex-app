# Spec Delta

## MODIFIED Requirements

### Requirement: Preferencias del cliente en el estado
Tras responder una consulta o una recomendación, un nodo `learn` SHALL extraer del mensaje del cliente las preferencias que declare sobre sí mismo y SHALL sumarlas a las preferencias del cliente (que se conservan según `memoria-largo-plazo`), sin repetidos, con a lo sumo 10 y de hasta 80 caracteres cada una, sin saltos de línea. Si la extracción falla, el flujo SHALL terminar igual y la falla SHALL registrarse. Los caminos de contacto y fuera de tema, y los mensajes moderados, no ejecutan `learn`.

#### Scenario: El cliente declara una preferencia
- **WHEN** el cliente dice «tengo gatos» al pedir una tela para sofá
- **THEN** queda una preferencia sobre los gatos y el mensaje siguiente la recibe

#### Scenario: Falla la extracción
- **WHEN** el modelo de extracción lanza un error
- **THEN** la respuesta ya enviada no cambia, no se pierden las preferencias anteriores y el log registra el fallo

