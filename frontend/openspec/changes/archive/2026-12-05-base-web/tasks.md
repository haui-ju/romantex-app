## 1. Proyecto y dependencias

- [x] 1.1 Crear el proyecto Next.js (`output: "export"`, TypeScript estricto, ESLint, `src/`, `.nvmrc`, scripts `dev`, `build`, `lint`, `typecheck`, `test`) y verificar que `pnpm build` genera `out/index.html`
- [x] 1.2 Instalar Tailwind, shadcn/ui (inicializado, con el componente `button`), `ai` y `@ai-sdk/react` en versión exacta, TanStack Query, Streamdown (con su `@source`) y Zod; verificar `pnpm install --frozen-lockfile` y `pnpm build`

## 2. Tema visual

- [x] 2.1 Copiar los exports del sistema de diseño, escribir `globals.css` (alias de shadcn, efectos y trama), cargar Inter y fijar `lang="es"` y modo oscuro; verificar en el navegador fondo, acento y fuente, también con preferencia clara
- [x] 2.2 Crear la página inicial con la marca ROMANTEX y un `button`; verificar con `out/` servido que no hay errores en la consola

## 3. Configuración

- [x] 3.1 Escribir el esquema Zod y `scripts/write-config.ts` (en `predev` y `prebuild`) con pruebas `node --test` de URL válida, barra final, ausente, inválida y prioridad del proceso; verificar `pnpm test`
- [x] 3.2 Crear `.env.example`, `.env` local y `frontend/.gitignore` para `public/config.json`; verificar con `git check-ignore` (solo lectura) que ambos quedan ignorados
- [x] 3.3 Crear los proveedores de TanStack Query y de configuración con su pantalla de error; verificar cambiando y borrando `out/config.json`

## 4. CI y documentación

- [x] 4.1 Crear `.github/workflows/frontend.yml` y agregar el ecosistema `npm` en `/frontend` a `.github/dependabot.yml` (ignorando mayores de `ai` y `@ai-sdk/*`); verificar la sintaxis YAML y que los comandos del flujo pasan en local desde `pnpm install --frozen-lockfile`
- [x] 4.2 Escribir `frontend/README.md` corto (comandos, variables, origen de los tokens); verificar que los comandos descritos funcionan

## Workflow follow-up

- El usuario hace el commit; el flujo de GitHub Actions se comprueba en el primer pull request.
- Archivar el change.
