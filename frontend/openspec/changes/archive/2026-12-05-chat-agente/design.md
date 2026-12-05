## Context

El contrato lo define `backend/app/api/contract/` (partes y eventos del UI Message Stream Protocol). `POST /chat` recibe `{"mensaje"}`; `GET /conversations/1/messages` devuelve `{"mensajes"}` listos para `useChat`. CORS admite `Content-Type` y `Accept`. Hay una sola conversación y el backend atiende un turno a la vez.

Comprobado en `ai` 7.1.1: al leer un evento `error` el cliente corta el flujo, así que el `data-contact` que el backend envía **después** del error se perdería.

## Goals / Non-Goals

**Goals:** usar `useChat` sin interpretar el SSE a mano y mantener el panel simple.

**Non-Goals:** botón de detener, regenerar, adjuntos, varias conversaciones.

## Decisions

- **Caja `src/chat/`** con puerta en `index.ts`, como `catalog/`: `contract.ts` (Zod), `history.ts`, `transport.ts`, `use-assistant.ts`.
- **Transporte:** `DefaultChatTransport` con `prepareSendMessagesRequest` (solo `mensaje`) y un `fetch` que convierte un estado de error en un fallo con el `detail` en español.
- **Error al final:** el transporte retiene el evento `error` y lo entrega cuando el flujo termina, para que `data-contact` llegue a la conversación. Es el único retoque al flujo.
- **Validación al dibujar:** cada parte `data-*` se valida con su esquema; la que falle se omite.
- **Historial:** TanStack Query; el hook lo coloca en `useChat` una vez. Una pregunta hecha antes de que llegue espera a que termine. Mientras carga, esqueleto.
- **Avances:** `onData` guarda la etiqueta de `data-status` (transitoria, no entra en los mensajes). Es texto del agente, no un indicador de carga genérico.
- **Estado compartido:** `useAssistant` vive en `HomeView`, así portada, ficha y panel envían por el mismo camino y la conversación sigue con el panel cerrado.
- **Componentes:** `components/advisor/` con un archivo por parte (`ProductCards`, `ComparisonTable`, `ActionButtons`, `ContactButton`, nombres de `solucion.md`) y uno que elige cuál dibujar.
- **Texto:** Streamdown, con imágenes desactivadas (las fotos solo llegan en tarjetas).
- **Imágenes:** las tarjetas pasan por `useImageUrl`, igual que el catálogo.

## Risks / Trade-offs

- [El formato del flujo cambia con otra versión mayor del AI SDK] → versión fijada y pruebas del transporte con un flujo SSE de ejemplo.
- [Probar con el agente real gasta saldo y su respuesta varía] → las pruebas usan flujos fijos; la revisión con el agente real la hace el usuario.
- [El `error` retrasado se muestra unos instantes después] → solo hasta el fin del flujo, que llega enseguida.
