## Why

El camino de contacto responde un texto provisional. El cliente que pide una cotización o hablar con un asesor debe recibir el botón de WhatsApp con un mensaje ya escrito que resume su consulta, que es la derivación humana que promete `solucion.md`. El contrato ya trae la parte `data-contact`, pero nadie la emite.

## What Changes

- Nodo `ContactNode` (`agent/nodes/contact.py`) con lógica propia: un modelo redacta un resumen corto de la consulta, el sistema arma el enlace `https://wa.me/<número>?text=<mensaje>` y el cliente recibe un texto fijo de la política más la parte `data-contact` (etiqueta, url y motivo).
- Nueva caja `assistant/contact/`: modelos (`ContactSummary`, `ContactLink`), construcción de la URL con el mensaje codificado y topes de longitud, el redactor del resumen (salida estructurada) y el servicio que une ambos.
- Configuración: variable `WHATSAPP_NUMBER` (solo dígitos, con código de país) en `.env` y `.env.example`; sin ella el camino responde que no puede derivar ahora y el servidor arranca igual.
- Nuevo dato `behavior-agent/contact-prompt.md` (cómo resumir) y textos de la política: `contact_reply`, `contact_button` y `contact_unavailable`; el camino `contacto` deja de tener respuesta fija. Versión del perfil 7 → 8.
- `ChatService` emite `data-contact` después del texto y antes de `data-actions`.
- Acción nueva `contact_advisor` en el diccionario («Hablar con un asesor», mensaje «Quiero hablar con un asesor»): los otros caminos pueden ofrecerla y al pulsarla el mensaje vuelve a pasar por el router y llega a contacto.
- Si el redactor falla, el resumen cae al texto del cliente recortado: el botón siempre sale.

## Capabilities

### New Capabilities
- `contacto-asesor`: resumen, enlace de WhatsApp, nodo y entrega de `data-contact`.

### Modified Capabilities
- `agente-conversacional`: la respuesta fija queda solo para fuera de tema y contacto tiene camino propio.
- `comportamiento-agente`: textos y prompt de contacto como datos; sin respuesta fija para contacto.
- `diccionario-acciones`: la acción `contact_advisor`.
- `servidor-api`: la variable `WHATSAPP_NUMBER`.

## Impact

- Código: `assistant/contact/` (nueva), `agent/nodes/contact.py`, `agent/graph.py` y `factory.py`, `behavior/` (modelo, lector), `common/settings.py`, `api/chat/service.py`.
- Datos: `behavior-agent/` (contact-prompt.md, policy v8, actions.yaml), `.env.example`, `solucion.md`.
- Sin cambios de base ni de contrato (la parte `data-contact` ya existe).
- Fuera de alcance: guardar la derivación en `chat.ejecuciones` (B25), memoria de la conversación para un resumen mejor (B23) y moderación (B22).
