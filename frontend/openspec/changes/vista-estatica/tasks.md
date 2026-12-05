## 1. Tema y configuración

- [ ] 1.1 Recopiar los tokens de la corrida `05-12-2026-16-45-34-fork`, cargar Instrument Serif y quitar la trama de la web; verificar colores y fuentes en el navegador y anotar el origen en el README
- [ ] 1.2 Añadir `IMAGES_URL` a `.env`, `.env.example`, `write-config.ts`, el esquema, el CI y el README, con `resolveImageUrl`; verificar con pruebas de ruta relativa, completa, vacía e inválida

## 2. Datos de ejemplo

- [ ] 2.1 Escribir los esquemas del catálogo y capturar los datos de ejemplo de la API; verificar con una prueba que todos cumplen el esquema
- [ ] 2.2 Escribir `source.ts` y `filters.ts`; verificar con pruebas de color, uso, texto con tildes, sin resultados y detalle de otro color

## 3. Vista

- [ ] 3.1 Cabecera con buscador y portada (seda, panel de pregunta, muestra de tela); verificar en el navegador el cambio de color y de tela, sin WebGL y con movimiento reducido
- [ ] 3.2 Mosaico y filtros; verificar en el navegador filtros combinados, cambio de color sin abrir y estado sin resultados
- [ ] 3.3 Detalle con ficha y crédito; verificar apertura con Enter, cierre con Escape, retorno del foco y datos nulos
- [ ] 3.4 Botón y panel del asesor con la conversación de ejemplo; verificar preguntas desde la portada y el detalle y el cierre con Escape

## 4. Cierre

- [ ] 4.1 Revisar a 1440 y 390 px contra la maqueta, sin errores de consola ni desplazamiento horizontal, y pasar `pnpm lint`, `pnpm typecheck`, `pnpm test` y `pnpm build`

## Workflow follow-up

- El usuario hace el commit; archivar el change.
