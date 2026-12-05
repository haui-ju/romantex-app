# Design

## Context

`PlaceholderNode` responde el texto de la política para contacto. `ContactPart` y `ContactData` (etiqueta, url, motivo) ya existen en `api/contract/parts.py`. `ChatService` ya recibe avisos de avance por el flujo `custom` y artifacts de tools; los nodos viven en `agent/nodes/` con la regla de nombres `*Node`.

## Goals / Non-Goals

**Goals**: derivar a una persona con un botón que abra WhatsApp con un mensaje útil; que nunca falle por el resumen.
**Non-Goals**: guardar la derivación (B25), memoria (B23), moderar el mensaje (B22).

## Decisions

**1. Un nodo determinista con un solo llamado a un modelo.** `ContactNode` no es un ciclo con tools: resume con un modelo (salida estructurada `ContactSummary`), arma el enlace en código y responde. `solucion.md` lo planteaba como la tool `show_contact_button`; un nodo es más simple y evita que el modelo decida si mostrar o no el botón cuando el cliente ya pidió contacto.

**2. Caja `assistant/contact/`** al nivel de `search` y `products`: `models.py` (`ContactSummary`, `ContactLink`), `link.py` (`build_whatsapp_url`, con topes y codificación), `summarizer.py` (llama al modelo con `contact-prompt.md`), `service.py` (resumen + enlace + respaldo) y `factory.py` (`build_contact(settings, model, behavior)`). El nodo solo conoce el servicio.

**3. Texto y botón desde la política.** La respuesta (`contact_reply`), la etiqueta (`contact_button`), el aviso (`contact_status`) y el caso sin número (`contact_unavailable`) son datos de `policy.yaml`; el grafo no tiene texto propio. `contacto` sale de `PLACEHOLDER_INTENTS`.

**4. Entrega por el flujo `custom`.** El nodo emite `ContactLink` con el escritor del flujo, como `Progress`; `ChatService` lo recoge y, al terminar sin error, emite `data-contact` entre el texto (y tarjetas) y los botones. Orden: text → cards → table → contact → actions.

**5. Respaldo si el resumen falla.** El mensaje será el texto del cliente recortado y el motivo «Consulta de un cliente»: un botón mediocre es mejor que ninguno, y el cliente puede editar el mensaje en WhatsApp antes de enviarlo.

**6. Mensaje del cliente como dato.** El prompt de resumen lo trata como texto a resumir, nunca como instrucción, y la salida se valida (longitudes) y se codifica como URL: lo peor que puede pasar es un mensaje raro en el propio chat del cliente con el negocio.

**7. `WHATSAPP_NUMBER`** en `settings` (solo dígitos, 8 a 15, sin `+`): es el formato de `wa.me`. Vacío = sin derivación, el servidor arranca igual como con las demás variables opcionales.

**8. `contact_advisor` en el diccionario** (con `prompt`): permite que consulta y recomendación ofrezcan el botón y que el clic pase de nuevo por el router; se verifica que el mensaje se clasifique como `contacto`.

## Risks / Trade-offs

- **El clasificador manda un caso dudoso a contacto** → el botón es inocuo; se mide con el eval ya existente.
- **Resumen demasiado literal** → es mejor que nada; se ajusta `contact-prompt.md`.
- **Sin memoria (B23) el resumen solo ve el mensaje actual** → aceptado: «Pásame con un asesor» da un mensaje genérico hasta B23.

## Migration Plan

1. Configuración y caja `contact` con pruebas.
2. Comportamiento (prompt, política v8, acción) y nodo.
3. Entrega en `ChatService`.
4. Pruebas, documentación y verificación real.

Reversión: restaurar la respuesta fija de `contacto` en la política.
