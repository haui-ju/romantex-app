# reintentos-openai Specification

## Purpose
Que un fallo pasajero de OpenAI no llegue al cliente, y que si el fallo persiste el cliente tenga una salida a un asesor.

## Requirements

### Requirement: Reintentos con espera creciente
Las llamadas a OpenAI de la respuesta, el clasificador, el SQL y los embeddings SHALL reintentarse hasta `OPENAI_MAX_RETRIES` veces (2 por defecto) ante errores pasajeros (límite de uso, errores 5xx, corte de red o tiempo agotado), con espera creciente entre intentos, y SHALL agotar el tiempo a los `OPENAI_TIMEOUT_SECONDS` (30 por defecto). Los reintentos SHALL quedar en el log sin incluir el texto del cliente.

#### Scenario: Corte pasajero
- **WHEN** OpenAI responde con un error 5xx al primer intento y bien al segundo
- **THEN** el cliente recibe la respuesta normal y el log muestra el reintento

#### Scenario: OpenAI no responde
- **WHEN** todos los intentos fallan
- **THEN** la respuesta termina con el evento de error y el texto genérico de `policy.yaml`

### Requirement: La moderación no reintenta
La moderación de la entrada SHALL NOT reintentar: si falla, el mensaje pasa como hasta ahora.

#### Scenario: Moderación caída
- **WHEN** la API de moderación no responde
- **THEN** el mensaje sigue su camino sin esperar reintentos

### Requirement: Salida a un asesor cuando la respuesta falla
Si la respuesta falla y hay `WHATSAPP_NUMBER`, el flujo SHALL entregar antes de terminar la parte `data-contact` con el botón de WhatsApp armado con el mensaje del cliente, sin llamar a ningún modelo. Sin número, SHALL terminar solo con el error. La respuesta fallida SHALL seguir sin guardarse en el historial.

#### Scenario: Respuesta fallida con número configurado
- **WHEN** el agente falla tras los reintentos
- **THEN** el flujo trae el evento de error, la parte `data-contact` con el mensaje del cliente en el enlace y termina con `finish` de razón `error`

#### Scenario: Sin número
- **WHEN** el agente falla y no hay `WHATSAPP_NUMBER`
- **THEN** el flujo trae solo el evento de error
