# Infra

Todo lo que hace falta para **correr** el sistema, separado del código de la aplicación. Esta carpeta tendrá dos partes, según dónde corra:

| Carpeta | Dónde corre | Estado |
|---|---|---|
| [`local/`](local/README.md) | Tu computadora, con Docker | Existe: levanta la base de datos (PostgreSQL con pgvector) y, cuando exista `backend/Dockerfile`, la API |
| `aws/` (nombre provisional) | AWS | Pendiente: plantillas de CloudFormation y los scripts `up.sh`, `down.sh`, `backup.sh`, `restore.sh` y `check.sh` (ver `solucion.md`) |

Por eso el README y los archivos de Docker están dentro de `local/` y no en esta raíz: esta raíz queda para lo que sea común a las dos partes, y cada parte lleva sus propios archivos y su propio README.

Cada parte tiene su propio `.env` con lo que necesita para trabajar. El `.env` de `local/` guarda solo las claves y los puertos con los que Docker crea la base; el backend tiene el suyo con las URL de conexión (ver `../backend/README.md`).

`openspec/` contiene los cambios y especificaciones de esta parte.
