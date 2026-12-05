# asesor-flotante Specification

## Purpose
Deja el asistente a mano en toda la vista sin sacar al cliente del catálogo.

## Requirements

### Requirement: Botón y panel flotantes
El sitio SHALL mostrar abajo a la derecha el botón del asesor, que abre y cierra un panel rotulado como asistente virtual.

#### Scenario: Teclado
- **WHEN** el panel está abierto y el usuario pulsa Escape
- **THEN** el panel se cierra y el foco vuelve al botón

### Requirement: Preguntar desde la vista
Una pregunta escrita en la portada, un ejemplo o «Preguntar por esta tela» SHALL abrir el panel con ese texto. Mientras no haya conexión con el asistente, la conversación SHALL ser de ejemplo y no SHALL enviar nada.

#### Scenario: Pregunta desde la portada
- **WHEN** el usuario envía «Algo para cortinas» desde la portada
- **THEN** se abre el panel con ese mensaje y una respuesta de ejemplo marcada como tal
