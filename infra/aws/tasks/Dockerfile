# Tareas temporales dentro de la VPC: inicializar, cargar, respaldar y restaurar la base. Contexto: project/app.
FROM ghcr.io/astral-sh/uv:0.12.6 AS uv

FROM python:3.12-slim

# El cliente debe ser de la misma versión mayor que RDS o superior: pg_dump falla contra un servidor más nuevo.
RUN apt-get update && apt-get upgrade -y --no-install-recommends \
    && apt-get install -y --no-install-recommends postgresql-client-17 awscli \
    && rm -rf /var/lib/apt/lists/*
RUN useradd --system --uid 10001 --create-home app

COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app/backend
COPY backend/pyproject.toml backend/uv.lock ./
RUN UV_PYTHON_DOWNLOADS=never UV_COMPILE_BYTECODE=1 uv sync --frozen --no-dev --no-install-project

COPY backend/app ./app
COPY backend/db ./db
COPY data/salida/sql /app/data/salida/sql
COPY infra/local/init/00-init.sh /app/infra/00-init.sh
COPY infra/shared/backend-sql.sh /app/infra/backend-sql.sh
COPY --chmod=755 infra/aws/tasks/entrypoint.sh /app/infra/entrypoint.sh

ENV PATH="/app/backend/.venv/bin:$PATH" PYTHONUNBUFFERED=1 CATALOGO_DIR=/app/data/salida
USER app
ENTRYPOINT ["/app/infra/entrypoint.sh"]
