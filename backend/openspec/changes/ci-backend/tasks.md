## 1. Pruebas con variables de entorno

- [ ] 1.1 `tests/support/database_env.py` ya lee `DB_HOST`, `DB_PORT`, `DB_<ROL>_USER` y las cuatro claves del entorno y luego de `infra/local/.env` (hecho al parametrizar los usuarios); falta la prueba unitaria de `detect_server` con `monkeypatch` y verificar que el flujo defina las variables; agregar la prueba unitaria de `detect_server` para ambos órdenes (con `monkeypatch`)
- [ ] 1.2 En `tests/conftest.py`, con `REQUIRE_DATABASE=1` fallar la sesión si no hay servidor en lugar de omitir las pruebas de integración; probarlo

## 2. Controles locales

- [ ] 2.1 Crear `.pre-commit-config.yaml` en la raíz de `project/app/` con `ruff-check` y `ruff-format` (solo `backend/`, misma versión que `uv.lock`), `gitleaks` en cada commit y `pyright` en `pre-push`
- [ ] 2.2 Comprobar en local con `uvx pre-commit run --all-files` y con un commit de prueba que contiene una clave falsa reconocible (debe rechazarse; no se conserva el commit)

## 3. Flujo de GitHub Actions

- [ ] 3.1 Obtener con `gh api` los SHA completos de `actions/checkout` y `astral-sh/setup-uv` y fijar las versiones de `uv` y de gitleaks
- [ ] 3.2 Escribir `.github/workflows/backend.yml` con los disparadores, `paths`, `concurrency`, `permissions` mínimos y los trabajos `quality`, `tests` (servicio pgvector, claves generadas, `00-init.sh`, `REQUIRE_DATABASE=1`) y `secrets` (historial completo)
- [ ] 3.3 Escribir `.github/dependabot.yml` (ecosistemas `uv` en `/backend` y `github-actions` en `/`, semanal, hacia `dev`, con grupos minor y patch)
- [ ] 3.4 Validar con `actionlint` (imagen de Docker) y comprobar que el flujo no menciona `OPENAI_API_KEY` ni `secrets.`

## 4. Verificación y documentación

- [ ] 4.1 Ejecutar las órdenes del flujo en local con las variables de entorno apuntando a la base de `infra/local` (sin depender de `.env`): `ruff check`, `ruff format --check`, `pyright` y `pytest`, y comprobar con el resumen real que no hay pruebas omitidas
- [ ] 4.2 Documentar en `backend/README.md` el CI, `pre-commit` (instalación), las variables de entorno de las pruebas y los nombres de las comprobaciones para la protección de ramas; actualizar la fila B3 de `pasos-app.md`
