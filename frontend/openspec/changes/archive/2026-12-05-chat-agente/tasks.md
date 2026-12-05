## 1. Caja del chat

- [x] 1.1 Escribir los esquemas de las partes y del historial; verificar con pruebas de partes válidas, inválidas, URL no permitida y acción desconocida
- [x] 1.2 Escribir el transporte (solo el último mensaje, errores con `detail`, `error` al final) y la lectura del historial; verificar con pruebas sobre flujos SSE fijos, 422, 503 y red caída
- [x] 1.3 Escribir `useAssistant` (historial, envío, avances, ocupado, pregunta en espera); verificar con `pnpm typecheck` y `pnpm lint`

## 2. Panel

- [x] 2.1 Conversación con Markdown, aviso de avance, desplazamiento al final, esqueleto del historial y errores, devolviendo el texto no enviado; verificar con `pnpm build`
- [x] 2.2 Tarjetas, tabla, botones y contacto, conectados a la ficha; verificar con pruebas de la selección de botones visibles y `pnpm build`
- [x] 2.3 Enviar desde la portada y la ficha y retirar la conversación de ejemplo; verificar que no quedan referencias a ella

- [x] 2.4 Pulir el panel: tamaño, campo que crece, tarjetas, botones, estado de «pensando», desplazamiento y Markdown; verificar con `pnpm lint`, `pnpm typecheck` y `pnpm build`; el aspecto lo revisa el usuario

## 3. Cierre

- [x] 3.1 Actualizar el README y pasar `pnpm lint`, `pnpm typecheck`, `pnpm test` y `pnpm build`

## Workflow follow-up

- El usuario revisa en el navegador con el agente real (consulta, recomendación, comparación, contacto y recarga); Playwright solo si lo pide.
- El usuario hace el commit; archivar el change.
