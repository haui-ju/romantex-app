# Entorno local

Base de datos PostgreSQL (con pgvector) en Docker, en tu máquina. Parte `local/` de [`infra/`](../README.md). Requiere Docker con Compose v2.

## Levantar

```bash
cp .env.example .env   # una sola vez; completa las claves
./dev.sh up            # enciende la base
./dev.sh init          # crea usuarios, esquemas y tablas
```

Después carga los datos desde `../../backend` (ver su README).

## Comandos

| Comando                    | Cuándo usarlo                                                          |
| -------------------------- | ---------------------------------------------------------------------- |
| `./dev.sh up`              | Para encender la base (y la API, cuando exista `backend/Dockerfile`)   |
| `./dev.sh init`            | Después de `up`, o si cambias los `backend/db/*.sql`. Se puede repetir |
| `./dev.sh estado`          | Para ver si está corriendo                                             |
| `./dev.sh psql [usuario]`  | Consola SQL (por defecto `admin`)                                      |
| `./dev.sh logs [servicio]` | Para ver los registros                                                 |
| `./dev.sh scan`            | Construye la imagen y la revisa con Trivy (requiere `trivy` instalado)  |
| `./dev.sh build-arm64`     | Construye la imagen ARM64 (de AWS); imprime el comando de emulación si falta |
| `./dev.sh down`            | Para apagar. **Conserva** los datos                                    |
| `./dev.sh reset`           | Para empezar de cero. **Borra** los datos. Pide escribir «borrar»      |
