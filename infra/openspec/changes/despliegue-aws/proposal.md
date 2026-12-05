# Proposal

## Why

El asistente solo corre en la máquina del equipo. `solucion.md` §8 a §11 pide desplegarlo en AWS (`us-east-2`) con scripts que lo enciendan y apaguen sin perder datos, para validarlo y presentarlo gastando lo mínimo.

## What Changes

- Plantillas de CloudFormation en tres pilas: **base** (permanente: VPC, ECR, S3 y CloudFront, bucket de respaldos, clúster, roles, logs y presupuesto), **datos** (RDS) y **api** (ECS Express Mode en ARM64).
- Una imagen de tareas temporales para inicializar la base, cargarla, respaldarla y restaurarla dentro de la VPC.
- Scripts `secrets.sh`, `up.sh`, `down.sh`, `backup.sh`, `restore.sh`, `check.sh` y `validate.sh` (cfn-lint, shellcheck y Trivy).
- Panel de CloudWatch, retención de logs de 7 días y alerta de AWS Budgets.

## Capabilities

### New Capabilities
- `infraestructura-aws`: recursos permanentes, red, seguridad y secretos.
- `despliegue-app`: encender y publicar la base y la API.
- `respaldo-restauracion`: respaldar antes de apagar y recuperar el estado.
- `observabilidad-costos`: ver la operación y evitar gastos olvidados.

### Modified Capabilities

## Impact

Carpeta nueva `infra/aws/`, `infra/README.md` y `.gitignore`. Crea recursos en una cuenta de AWS que consumen créditos. En `backend/` solo cambian los triggers de `db/02-rag.sql` y `db/03-diccionario-datos.sql` para que el respaldo se pueda restaurar; sin cambios en `frontend/`; el frontend deberá leer `config.json` y publicar sin borrar `imagenes/` ni `config.json` del bucket. CI/CD (I2) y pruebas de carga (I3) quedan fuera.
