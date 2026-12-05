#!/usr/bin/env bash
# Órdenes de las tareas temporales: init (como admin) y prepare, backup, restore (como carga).
set -euo pipefail

HERE=/app/infra
# shellcheck source=../../shared/backend-sql.sh
source "$HERE/backend-sql.sh"

fail() { echo "error: $*" >&2; exit 1; }

: "${PGHOST:?falta PGHOST}" "${DB_NAME:?falta DB_NAME}"

# La URL de la carga se arma aquí: la contraseña llega de SSM y el servidor, de la plantilla.
carga_url() { echo "postgresql://$DB_CARGA_USER:$DB_CARGA_PASSWORD@$PGHOST:${PGPORT:-5432}/$DB_NAME"; }

psql_as() {
  local variables=() password
  mapfile -t variables < <(role_variables)
  case "$1" in
    "$DB_CARGA_USER") password="$DB_CARGA_PASSWORD" ;;
    "$DB_APP_USER") password="$DB_APP_PASSWORD" ;;
    "$DB_SQL_LECTOR_USER") password="$DB_SQL_LECTOR_PASSWORD" ;;
    *) password="$DB_ADMIN_PASSWORD" ;;
  esac
  PGPASSWORD="$password" psql -v ON_ERROR_STOP=1 -q -U "$1" -d "$DB_NAME" "${variables[@]}"
}

loader() {
  DATABASE_URL_CARGA="$(carga_url)" \
    DATABASE_URL_SQL_LECTOR="postgresql://$DB_SQL_LECTOR_USER:$DB_SQL_LECTOR_PASSWORD@$PGHOST:${PGPORT:-5432}/$DB_NAME" \
    python -m app.loader "$1"
}

has_data() {
  local count
  # Un fallo aquí no puede leerse como «base vacía»: se cargaría la semilla encima de un estado desconocido.
  count="$(PGPASSWORD="$DB_CARGA_PASSWORD" psql -U "$DB_CARGA_USER" -d "$DB_NAME" -Atc 'SELECT count(*) FROM negocio.telas')" ||
    fail "no se pudo consultar la base"
  (( count > 0 ))
}

latest_exists() {
  local count
  # Si S3 no responde hay que detenerse: sin esto un permiso mal puesto cargaría la semilla y pisaría el respaldo.
  count="$(aws s3api list-objects-v2 --bucket "$BACKUP_BUCKET" --prefix latest.dump --no-paginate --query KeyCount --output text)" ||
    fail "no se pudo consultar el bucket de respaldos"
  (( count > 0 ))
}

cmd_init() {
  PGPASSWORD="$DB_ADMIN_PASSWORD" bash "$HERE/00-init.sh"
  run_backend_sql /app/backend/db psql_as
}

# Deja la base lista: si está vacía restaura el último respaldo o, sin respaldo, carga la semilla.
cmd_prepare() {
  : "${BACKUP_BUCKET:?falta BACKUP_BUCKET}"
  if has_data; then
    echo "la base ya tiene datos: no se carga ni se restaura"
  elif latest_exists; then
    cmd_restore
    return
  else
    echo "sin respaldo: se carga la semilla"
    loader semilla
    loader reembed
  fi
  loader checkpointer
  loader verificar
}

cmd_backup() {
  : "${BACKUP_BUCKET:?falta BACKUP_BUCKET}"
  local file stamp
  file="$(mktemp)"
  stamp="$(date -u +%Y%m%d-%H%M)"
  PGPASSWORD="$DB_CARGA_PASSWORD" pg_dump -Fc -U "$DB_CARGA_USER" -d "$DB_NAME" \
    -n negocio -n rag -n diccionario_datos -n chat -f "$file"
  [[ -s "$file" ]] || fail "el respaldo salió vacío"
  aws s3 cp "$file" "s3://$BACKUP_BUCKET/backup-$stamp.dump"
  aws s3 cp "$file" "s3://$BACKUP_BUCKET/latest.dump"
  # S3 no tiene una regla «conservar los últimos N»: los más viejos se borran aquí.
  aws s3 ls "s3://$BACKUP_BUCKET/" | awk '{print $4}' | grep '^backup-.*\.dump$' | sort | head -n -5 |
    while read -r old; do aws s3 rm "s3://$BACKUP_BUCKET/$old"; done
  echo "respaldo listo: backup-$stamp.dump"
}

cmd_restore() {
  : "${BACKUP_BUCKET:?falta BACKUP_BUCKET}"
  local file list
  file="$(mktemp)" list="$(mktemp)"
  aws s3 cp "s3://$BACKUP_BUCKET/latest.dump" "$file"
  # Los esquemas ya los creó la inicialización y `carga` no puede crearlos: se restaura su contenido.
  pg_restore -l "$file" | grep -v -E ' SCHEMA - ' > "$list"
  PGPASSWORD="$DB_CARGA_PASSWORD" pg_restore -U "$DB_CARGA_USER" -d "$DB_NAME" -L "$list" \
    --clean --if-exists --single-transaction "$file"
  echo "respaldo restaurado"
  loader checkpointer
  loader verificar
}

case "${1:-}" in
  init | prepare | backup | restore) "cmd_$1" ;;
  *) fail "uso: entrypoint.sh {init|prepare|backup|restore}" ;;
esac
