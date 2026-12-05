## 1. Base de las pruebas

- [ ] 1.1 Instalar `@playwright/test`, escribir la configuración, el servidor de `out/` y la API simulada, y ajustar `.gitignore`, ESLint y `package.json`; verificar con un recorrido que abre el catálogo sin backend

## 2. Recorridos

- [ ] 2.1 Catálogo (filtros, búsqueda, borrar filtros) y ficha (Enter, Escape, foco, cambio de color, sin saltos al abrir); verificar con `pnpm e2e`
- [ ] 2.2 Asesor: historial, envío (cuerpo `mensaje`), respuesta con tarjetas y botones, «Ver detalle» y error con contacto; verificar con `pnpm e2e`
- [ ] 2.3 Fallo del catálogo con «Reintentar», ficha retirada y vista a 390 px sin desplazamiento horizontal; verificar con `pnpm e2e`

## 3. CI y cierre

- [ ] 3.1 Añadir el trabajo `e2e` a `frontend.yml` y el comando al README; verificar la sintaxis YAML y pasar instalación limpia, `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build` y `pnpm e2e` tres veces seguidas

## Workflow follow-up

- El usuario hace el commit; el trabajo de CI se comprueba en el siguiente pull request.
- Archivar el change.
