# Spec Delta

## MODIFIED Requirements

### Requirement: Salida a un asesor cuando la respuesta falla
Si la respuesta falla y hay `WHATSAPP_NUMBER`, el flujo SHALL entregar antes de terminar la parte `data-contact` con el botón de WhatsApp armado con el mensaje del cliente, sin llamar a ningún modelo. Sin número, SHALL terminar solo con el error. El botón SHALL NOT guardarse en el historial.

#### Scenario: Respuesta fallida con número configurado
- **WHEN** el agente falla tras los reintentos
- **THEN** el flujo trae el evento de error, la parte `data-contact` con el mensaje del cliente en el enlace y termina con `finish` de razón `error`

#### Scenario: Sin número
- **WHEN** el agente falla y no hay `WHATSAPP_NUMBER`
- **THEN** el flujo trae solo el evento de error
