#!/usr/bin/env bash
# Ejecuta los SQL de backend/db/ en orden. Lo usan el entorno local y la tarea de inicialización de AWS.

# Convierte la clave lógica de un rol en su nombre real, tomado del entorno.
role_name() {
  case "$1" in
    admin) echo "$DB_ADMIN_USER" ;;
    carga) echo "$DB_CARGA_USER" ;;
    app) echo "$DB_APP_USER" ;;
    sql_lector) echo "$DB_SQL_LECTOR_USER" ;;
    *) echo "error: rol desconocido en un SQL del backend: $1" >&2; return 1 ;;
  esac
}

# run_backend_sql <carpeta> <función>: la función recibe el rol y lee el SQL por la entrada estándar.
run_backend_sql() {
  local folder="$1" run="$2" files=() file key role
  [[ -d "$folder" ]] && mapfile -t files < <(find "$folder" -maxdepth 1 -name '[0-9][0-9]-*.sql' | sort)
  if (( ${#files[@]} == 0 )); then
    echo "aviso: no hay SQL en $folder; se crearon solo la base, los esquemas y los usuarios"
    return 0
  fi
  for file in "${files[@]}"; do
    # La línea `-- usuario: <clave>` nombra el rol de forma lógica (carga, app, sql_lector).
    key="$(sed -nE '1,5s/^-- usuario: *([a-z_]+).*/\1/p' "$file" | head -1)"
    role="$(role_name "${key:-carga}")" || return 1
    echo "ejecutando $(basename "$file") como $role"
    "$run" "$role" < "$file" || { echo "error: falló $(basename "$file")" >&2; return 1; }
  done
}

# Los nombres de los demás usuarios llegan a los SQL como variables de psql (:"app_user", :"sql_lector_user"...).
role_variables() {
  printf '%s\n' -v "admin_user=$DB_ADMIN_USER" -v "carga_user=$DB_CARGA_USER" \
    -v "app_user=$DB_APP_USER" -v "sql_lector_user=$DB_SQL_LECTOR_USER"
}
