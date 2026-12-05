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
Una pregunta escrita en la portada, un ejemplo o «Preguntar por esta tela» SHALL abrir el panel y enviarla al asistente. Si el asistente está respondiendo, el texto SHALL quedar en el campo sin enviarse.

#### Scenario: Pregunta desde la portada
- **WHEN** el usuario envía «Algo para cortinas» desde la portada
- **THEN** se abre el panel, el mensaje se envía y aparece la respuesta
