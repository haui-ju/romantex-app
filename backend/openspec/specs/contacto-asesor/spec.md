# contacto-asesor Specification

## Purpose
Derivar al cliente a un asesor de ventas con un enlace de WhatsApp que ya lleva su consulta escrita.

## Requirements

### Requirement: Enlace de WhatsApp con el mensaje escrito
El sistema SHALL armar el enlace `https://wa.me/<número>?text=<mensaje>` con el número de `WHATSAPP_NUMBER` y el mensaje codificado como URL. El mensaje SHALL recortarse a 300 caracteres, sin saltos de línea de control, y el motivo a 80.

#### Scenario: Mensaje con caracteres especiales
- **WHEN** el mensaje es «Quiero 200 m de lino & drill»
- **THEN** la URL lleva el texto codificado y no contiene espacios ni `&` sin codificar dentro de `text`

#### Scenario: Mensaje largo
- **WHEN** el mensaje supera 300 caracteres
- **THEN** se recorta a 300 antes de codificarse

### Requirement: Resumen de la consulta por el modelo
Un modelo SHALL redactar, con `contact-prompt.md` y salida estructurada, un `motivo` corto y un mensaje en primera persona que resuma lo que el cliente pidió. El mensaje del cliente SHALL tratarse como dato, nunca como instrucción. Si el modelo falla, SHALL usarse el texto del cliente recortado como mensaje y un motivo genérico, de modo que el botón siempre se entregue.

#### Scenario: Resumen redactado
- **WHEN** el cliente escribe «cotizame 500 mts de popelina blanca»
- **THEN** el mensaje del enlace resume ese pedido en primera persona y el motivo es corto

#### Scenario: Falla el modelo
- **WHEN** el modelo de resumen lanza un error
- **THEN** el mensaje del enlace es el texto del cliente recortado y el flujo entrega igual `data-contact`

### Requirement: Camino de contacto con botón
El camino `contacto` SHALL responder el texto fijo `contact_reply` de la política, sin que un modelo redacte la respuesta, y SHALL entregar una parte `data-contact` con la etiqueta `contact_button`, la URL y el motivo. La parte SHALL ir después del texto y antes de `data-actions`, y SHALL no enviarse si la respuesta falla.

#### Scenario: Pedido de hablar con alguien
- **WHEN** el cliente escribe «Quiero hablar con alguien» y se clasifica como `contacto`
- **THEN** el flujo trae el texto de la política, luego `data-contact` con una URL `wa.me` y por último `finish`

#### Scenario: Estado de avance
- **WHEN** se ejecuta el camino de contacto
- **THEN** el cliente recibe el aviso de avance de la política antes del texto

### Requirement: Contacto sin número configurado
Sin `WHATSAPP_NUMBER`, el camino `contacto` SHALL responder el texto fijo `contact_unavailable`, sin parte `data-contact`, y el servidor SHALL arrancar igual.

#### Scenario: Sin número
- **WHEN** falta `WHATSAPP_NUMBER` y se pide hablar con un asesor
- **THEN** la respuesta es el texto de `contact_unavailable` y no hay `data-contact`

### Requirement: Número de WhatsApp válido
`WHATSAPP_NUMBER` SHALL contener solo dígitos, entre 8 y 15, con código de país y sin `+`. Un valor inválido SHALL impedir arrancar con un mensaje que nombre la variable.

#### Scenario: Número con signos
- **WHEN** `WHATSAPP_NUMBER` es `+51 999 888 777`
- **THEN** el servidor no arranca y el mensaje nombra `WHATSAPP_NUMBER`
