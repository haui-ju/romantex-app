# Design

## Context

Existen la imagen del backend (probada en ARM64 emulado), `infra/local/init/00-init.sh`, los SQL de `backend/db/`, la carga (`python -m app.loader`) y la semilla e imágenes en `data/salida/`. La imagen de la API no incluye ni `db/` ni la semilla. En la máquina hay AWS CLI con los perfiles `trabajo` y `personal`, ninguno por defecto.

**Comprobado en la tarea 1.1** (05-12-2026, perfil `personal`, solo lectura): cuenta en plan gratuito con 100 USD de créditos hasta el 05-06-2027, sin recursos previos; `us-east-2` ofrece PostgreSQL 17.10 en `db.t4g.micro`; el esquema de `AWS::ECS::ExpressGatewayService` admite `TaskDefinitionArn`, que según la ayuda del CLI exige un contenedor `Main` con un puerto TCP con nombre y compatibilidad con Fargate. La arquitectura se fija en esa definición.

## Goals / Non-Goals

**Goals:** levantar y apagar el prototipo de forma repetible, sin perder datos y sin recursos caros olvidados.

**Non-Goals:** GitHub Actions y OIDC (I2), Locust contra el ALB (I3), dominio propio, RDS Multi-AZ, publicar el frontend.

## Decisions

**1. Tres pilas.** `romantex-base` (casi sin costo, no se elimina), `romantex-datos` y `romantex-api` (temporales). RDS y la API van separadas porque la dirección de la base se conoce antes de crear el servicio.

**2. Red:** VPC con dos subredes públicas (ALB y tareas con IP pública) y dos privadas (RDS exige dos zonas en su grupo de subredes). Sin NAT Gateway.

**3. ECS Express Mode con definición de tarea propia** (`TaskDefinitionArn`) para fijar ARM64, secretos y logs. La documentación consultada indica que Express Mode admite ARM64, pero el esquema de CloudFormation no muestra un parámetro de arquitectura: **la tarea 1.1 lo confirma antes de escribir la plantilla**. Si no funciona, se detiene el apply y se decide entre x86_64 (parámetro previsto en `solucion.md` §13) o un servicio de ECS con su ALB.

**4. HTTPS:** el que Express Mode da con su dirección de AWS; no hace falta dominio ni certificado propio.

**5. Secretos:** CloudFormation no crea `SecureString`. `secrets.sh` genera las contraseñas y las sube a `/romantex/db/*`, junto con la clave de OpenAI, los modelos y el número de WhatsApp leídos de `infra/aws/.env` (no versionado). La contraseña de RDS se toma con referencia dinámica. Las URL de conexión se escriben en SSM cuando RDS ya existe. Cada rol lee solo sus parámetros.

**6. Imagen de tareas** (`infra/aws/tasks/Dockerfile`, contexto `project/app`): cliente de PostgreSQL 17, AWS CLI, la carga del backend, `db/*.sql`, `data/salida/sql` y el mismo `00-init.sh` del entorno local. *Descartado:* conectarse a RDS desde la PC, que está en subred privada.

**7. `up.sh`:** base → imágenes a ECR → datos → si hay `latest.dump`, restaura; si no, inicializa, carga con `CDN_BASE_URL` de CloudFront, `reembed` y `checkpointer` → fotos a S3 → API → `config.json` e invalidación → `verificar` y URL. Se puede repetir.

**8. Respaldo:** `pg_dump -Fc` de los cuatro esquemas a S3 como `latest.dump` y con fecha; la tarea borra las copias con fecha más allá de 5 (una regla de ciclo de vida de S3 no cuenta objetos) y `backup.sh` descarga una copia a `aws/backups/`. `down.sh` respalda primero y elimina solo si el objeto existe, no está vacío y es nuevo. La restauración usa el usuario `carga` sobre los esquemas que ya creó la inicialización.

**11. Dos cambios fuera de `aws/`, hallados al ensayar contra una base sin superusuario:** `00-init.sh` hace al administrador miembro de `carga`; los triggers de `backend/db/` comparan el vector como texto, porque `pg_restore` no podía recrearlos (`operator does not exist: public.vector = public.vector`).

**9. Escalado:** de 1 a 3 tareas con CPU media sobre 70 %.

**10. Perfil explícito:** los scripts exigen `AWS_PROFILE`, muestran cuenta y región y piden confirmación antes de crear o borrar.

**12. Menos espera** (tras medir el primer ciclo: servicio 5,6 min al crear y 8,1 al borrar; RDS 5,1 al crear): `down.sh` borra API y RDS a la vez después del respaldo, y las imágenes se etiquetan con la huella de su contenido para no reconstruir lo que no cambió (`FORCE_BUILD=si` fuerza). *Descartado:* crear RDS y API a la vez, porque la API necesita la dirección de la base.

**13. Túnel para mirar la base** (`tunnel.sh`): una tarea puente en la VPC y una sesión de Systems Manager con reenvío de puerto; se apaga al cerrar o a las 4 horas. *Descartado:* hacer RDS pública, contra `solucion.md` §8. **14. `publish-site.sh`** publica `frontend/out` sin borrar `imagenes/` ni subir el `config.json` local.

## Risks / Trade-offs

- [Mientras esté encendida, ALB, Fargate, RDS e IP públicas consumen créditos] → `down.sh`, `check.sh` y presupuesto.
- [Con varias tareas el turno único y la caché no se comparten] → la conversación no se rompe; queda documentado.
- [El corte por inactividad del ALB podría afectar al SSE] → la tarea de verificación prueba un chat completo.
- [El plan gratuito puede limitar algún servicio] → la tarea 1.1 revisa el tipo de cuenta antes de crear.

## Migration Plan

Primer despliegue sobre base vacía. Retroceso: `down.sh` quita las pilas temporales; la base se puede borrar a mano.

## Open Questions

- Ninguna: perfil `personal` y correo de la alerta en `aws/.env` (no versionado).
