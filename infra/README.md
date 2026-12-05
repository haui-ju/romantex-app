# Infra

Todo lo que hace falta para **correr** el sistema, separado del código de la aplicación. Esta carpeta tendrá dos partes, según dónde corra:

| Carpeta | Dónde corre | Estado |
|---|---|---|
| [`local/`](local/README.md) | Tu computadora, con Docker | Existe: levanta la base de datos (PostgreSQL con pgvector) y, cuando exista `backend/Dockerfile`, la API |
| `aws/` (nombre provisional) | AWS | Pendiente: plantillas de CloudFormation y los scripts `up.sh`, `down.sh`, `backup.sh`, `restore.sh` y `check.sh` (ver `solucion.md`) |

Por eso el README y los archivos de Docker están dentro de `local/` y no en esta raíz: esta raíz queda para lo que sea común a las dos partes, y cada parte lleva sus propios archivos y su propio README.

Cada parte tiene su propio `.env` con lo que necesita para trabajar. El `.env` de `local/` guarda solo las claves y los puertos con los que Docker crea la base; el backend tiene el suyo con las URL de conexión (ver `../backend/README.md`).

`openspec/` contiene los cambios y especificaciones de esta parte.

## AWS (`aws/`)

```bash
cd aws && cp .env.example .env   # una vez; indica el perfil y el correo
./validate.sh                    # revisa sin tocar AWS
./up.sh                          # enciende y muestra la URL
./down.sh                        # respalda y apaga lo que cobra por hora
FORCE_BUILD=si ./up.sh           # reconstruye las imágenes aunque el código no haya cambiado (parches)
```

| Script | Qué hace |
| --- | --- |
| `up.sh` | Base permanente, imágenes ARM64, RDS (restaura el último respaldo o carga la semilla), fotos, API y `config.json` |
| `down.sh` | Respalda y, solo si salió bien, elimina la API y RDS |
| `backup.sh` · `restore.sh` | Respaldo a S3 con copia en `aws/backups/` · reemplaza los datos por el último respaldo |
| `publish-site.sh` | Publica `frontend/out` en el sitio, sin tocar `imagenes/` ni `config.json` |
| `tunnel.sh` | Abre `localhost:15432` hacia RDS para DBeaver (necesita `session-manager-plugin`); la base sigue privada |
| `check.sh` | Lista lo etiquetado `project=romantex` y avisa si queda algo que cobra por hora |
| `secrets.sh` | Sube secretos y configuración a SSM (lo llama `up.sh`) |

| Pila | Contiene | Se elimina |
| --- | --- | :-: |
| `romantex-base` | Red, ECR, S3 + CloudFront, respaldos, clúster, roles, logs, presupuesto | No |
| `romantex-datos` | RDS y tareas temporales | Sí |
| `romantex-api` | ECS Express Mode (ARM64, 1 a 3 tareas) y panel | Sí |

El sitio público queda en la pila permanente: sigue accesible aunque la API esté apagada.
