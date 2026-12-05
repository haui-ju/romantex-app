## 1. Configuración

- [x] 1.1 `WHATSAPP_NUMBER` en `ServerSettings` (solo dígitos, 8 a 15) y en `.env.example`, con pruebas

## 2. Caja de contacto

- [x] 2.1 `assistant/contact/`: modelos, `build_whatsapp_url` con topes y codificación, y errores
- [x] 2.2 Redactor del resumen (salida estructurada) y servicio con respaldo si falla; fábrica `build_contact`

## 3. Comportamiento y nodo

- [x] 3.1 `contact-prompt.md`, `Behavior.contact_prompt`, textos `contact_*` en la política (v8) y `contacto` fuera de `PLACEHOLDER_INTENTS`
- [x] 3.2 `agent/nodes/contact.py` (`ContactNode`) y cableado en `graph.py` y `factory.py`; sin número responde `contact_unavailable`
- [x] 3.3 Acción `contact_advisor` en `actions.yaml`; su mensaje se verifica con el clasificador real (el eval no admite frases copiadas del prompt)

## 4. Entrega en el flujo

- [x] 4.1 `ChatService` emite `data-contact` entre el texto y los botones y no la envía si falla
- [x] 4.2 `solucion.md`: contacto como nodo determinista y orden de las partes

## 5. Pruebas y cierre

- [x] 5.1 Pruebas: URL, resumen y respaldo, nodo, política, lector, acción y flujo SSE
- [x] 5.2 `PATRON.md`, README y prueba de arquitectura (`contact` en los niveles)
- [x] 5.3 Suite, `ruff`, `pyright`, eval de intención y verificación real: «Quiero hablar con alguien» y «cotizame 200 metros de lino»
