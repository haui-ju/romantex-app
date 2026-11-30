# ROMANTEX · Asistente RAG en AWS

Repositorio del sistema. Una carpeta por parte, cada una con su propio `openspec/`:

| Carpeta | Qué contiene |
|---|---|
| `backend/` | FastAPI + LangGraph, Dockerfile y la carga de la base. Dueño del contrato de las partes del mensaje. |
| `frontend/` | Next.js (exportación estática), AI SDK y Streamdown, con los tokens del sistema de diseño. |
| `infra/` | CloudFormation, scripts `up.sh`, `down.sh`, `backup.sh`, `restore.sh`, `check.sh` y `docker compose` local. |
| `data/` | Generador del catálogo de demostración: CSV (incluido el texto de las fichas para el RAG) e imágenes en dos tamaños. |

La solución y la base de datos están documentadas en `solucion.md` y `db.md` del repositorio del informe.
El catálogo es de demostración: se basa en el tipo de telas que vende ROMANTEX, pero no son datos oficiales.
