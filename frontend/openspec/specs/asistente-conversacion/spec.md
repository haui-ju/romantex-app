# asistente-conversacion Specification

## Purpose
El cliente conversa con el asistente desde el panel y ve sus respuestas con telas reales, tal como las envía el agente.

## Requirements

### Requirement: Enviar un mensaje
El sitio SHALL enviar a `POST /chat` solo el texto del último mensaje, de hasta 1000 caracteres, y SHALL mostrar la respuesta a medida que llega. Mientras responde no SHALL enviar otro.

#### Scenario: Pregunta con respuesta
- **WHEN** el cliente envía «¿Qué telas rojas tienen?»
- **THEN** ve su mensaje, el texto que va llegando con formato Markdown y, al terminar, puede escribir de nuevo

### Requirement: Avisos de avance
El sitio SHALL mostrar el aviso de avance más reciente mientras no haya texto, y no SHALL conservarlo en la conversación.

#### Scenario: Consulta al catálogo
- **WHEN** llega «Consultando el catálogo…» y luego el texto
- **THEN** el aviso se ve primero y desaparece al aparecer el texto

### Requirement: Historial
Al cargar la página el sitio SHALL mostrar los mensajes guardados con sus componentes. Si no puede leerlos, el chat SHALL seguir disponible.

#### Scenario: Recargar la página
- **WHEN** el cliente recarga tras recibir tarjetas
- **THEN** vuelve a ver la conversación con las mismas tarjetas

#### Scenario: Historial no disponible
- **WHEN** la API responde 503 al historial
- **THEN** el panel lo avisa y permite escribir

### Requirement: Componentes de la respuesta
El sitio SHALL dibujar en su orden las tarjetas de producto, la tabla comparativa, los botones y el contacto, y SHALL omitir sin fallar una parte que no cumpla el contrato.

#### Scenario: Tarjeta
- **WHEN** el cliente pulsa una tarjeta
- **THEN** se abre la ficha de esa tela

#### Scenario: Tabla en un panel estrecho
- **WHEN** llega una comparación de cuatro telas
- **THEN** la tabla se desplaza dentro del panel sin desplazar la página

### Requirement: Botones del asistente
Un botón con `prompt` SHALL enviar ese mensaje, uno con `accion` `ver_detalle` SHALL abrir la ficha del `sku` y uno con `url` SHALL abrirla en otra pestaña. El sitio no SHALL mostrar acciones desconocidas ni enlaces que no sean `http` o `https`.

#### Scenario: Ver detalle
- **WHEN** el cliente pulsa «Ver detalle de Pana Fina»
- **THEN** se abre su ficha sin enviar un mensaje

#### Scenario: Enlace no permitido
- **WHEN** llega un botón con una URL `javascript:`
- **THEN** no se muestra

### Requirement: Contacto con un asesor
La parte de contacto SHALL mostrarse como botón de WhatsApp con su etiqueta, que abre el enlace en otra pestaña.

#### Scenario: Pedir un asesor
- **WHEN** el cliente escribe «Quiero hablar con alguien»
- **THEN** ve el botón de WhatsApp con el mensaje ya escrito en el enlace

### Requirement: Fallos del asistente
Si la respuesta falla, el sitio SHALL mostrar un mensaje en español y conservar lo ya recibido, incluido el contacto que llegue después del error.

#### Scenario: El agente falla a mitad
- **WHEN** el flujo trae texto, un error y luego el contacto
- **THEN** el cliente ve el texto parcial, el aviso y el botón de WhatsApp

#### Scenario: Asistente no disponible
- **WHEN** la API no responde o devuelve 503
- **THEN** el cliente ve el motivo y su texto vuelve al campo para reenviarlo

### Requirement: Escribir y leer con comodidad
El campo de mensaje SHALL crecer con el texto y enviar con Enter (Mayús + Enter salta de línea). Mientras llega una respuesta, el desplazamiento SHALL dejar la pregunta a la vista y SHALL detenerse si el cliente se desplaza, ofreciendo ir al final.

#### Scenario: Respuesta larga
- **WHEN** la respuesta no cabe en el panel
- **THEN** la pregunta queda arriba y aparece el botón para ir al final

#### Scenario: Mensaje de varias líneas
- **WHEN** el cliente pulsa Mayús + Enter
- **THEN** añade una línea sin enviar
