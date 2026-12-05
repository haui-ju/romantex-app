## MODIFIED Requirements

### Requirement: Preguntar desde la vista
Una pregunta escrita en la portada, un ejemplo o «Preguntar por esta tela» SHALL abrir el panel y enviarla al asistente. Si el asistente está respondiendo, el texto SHALL quedar en el campo sin enviarse.

#### Scenario: Pregunta desde la portada
- **WHEN** el usuario envía «Algo para cortinas» desde la portada
- **THEN** se abre el panel, el mensaje se envía y aparece la respuesta
