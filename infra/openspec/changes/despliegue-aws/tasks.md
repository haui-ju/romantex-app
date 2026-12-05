# Tasks

## 1. Comprobaciones previas

- [x] 1.1 Con el perfil elegido, solo lectura: cuenta, plan y región; esquema vigente de `AWS::ECS::ExpressGatewayService` y cómo fijar ARM64; versión de PostgreSQL 17 y pgvector en RDS. Verificación: resultados anotados en `design.md`.

## 2. Plantillas

- [x] 2.1 `base.yaml` (red, ECR, S3, CloudFront con OAC, respaldos con ciclo de vida, clúster, roles, logs, presupuesto). Verificación: `validate.sh`.
- [x] 2.2 `database.yaml` y `api.yaml` (RDS, definición ARM64, Express Mode, escalado, panel). Verificación: `validate.sh` y `validate-template`.

## 3. Tareas y scripts

- [x] 3.1 Imagen de tareas (init, carga, backup, restore). Verificación: ciclo completo contra la base local en Docker.
- [x] 3.2 `secrets.sh`, `up.sh`, `backup.sh`, `restore.sh`, `down.sh`, `check.sh`, `validate.sh`. Verificación: shellcheck y casos sin perfil, sin `.env` y respaldo fallido sin tocar AWS.

- [x] 3.3 Borrado en paralelo e imágenes reutilizadas por huella. Verificación: `validate.sh` y AWS simulado; los tiempos reales se miden en 4.2.

- [x] 3.4 `publish-site.sh` y `tunnel.sh` con la tarea puente. Verificación: sitio 200; consulta a RDS por el túnel y tarea apagada al cerrar.

## 4. Despliegue real (con tu autorización)

- [x] 4.1 `up.sh` sobre base vacía; chat, catálogo, fotos, panel y logs. Verificación: evidencia de cada uno.
- [ ] 4.2 `down.sh`, `check.sh`, `up.sh` restaurando y `down.sh` final. Verificación: historial recuperado y nada que cueste por hora.

## 5. Cierre

- [ ] 5.1 `infra/README.md`, `.gitignore`, `pasos-app.md` y nota para el frontend.
