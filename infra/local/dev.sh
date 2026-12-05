#!/usr/bin/env bash
set -euo pipefail

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$AQUI/../../backend"
SQL_BACKEND="$BACKEND/db"

dc() { docker compose -f "$AQUI/docker-compose.yml" --profile api "$@"; }
fallar() { echo "error: $*" >&2; exit 1; }

cargar_env() {
  [[ -f "$AQUI/.env" ]] || fallar "falta local/.env: copia .env.example a .env y completa los valores (cp .env.example .env)"
  set -a
  source "$AQUI/.env"
  set +a
}

puerto_ocupado() { ss -ltn "sport = :$1" | grep -q LISTEN; }

verificar_puerto() {
  local puerto="$1" variable="$2"
  puerto_ocupado "$puerto" && fallar "el puerto $puerto está ocupado; cambia $variable en local/.env"
  return 0
}

esperar_db() {
  for _ in $(seq 1 30); do
    [[ "$(dc ps --format '{{.Health}}' db)" == healthy ]] && return 0
    sleep 2
  done
  fallar "la base no quedó sana a tiempo; revisa ./dev.sh logs db"
}

# Convierte la clave lógica de un rol en su nombre real, tomado del .env.
nombre_de_usuario() {
  case "$1" in
    admin) echo "$DB_ADMIN_USER" ;;
    carga) echo "$DB_CARGA_USER" ;;
    app) echo "$DB_APP_USER" ;;
    sql_lector) echo "$DB_SQL_LECTOR_USER" ;;
    *) fallar "rol desconocido en un SQL del backend: $1" ;;
  esac
}

corriendo() { [[ -n "$(dc ps --status running --format '{{.Service}}' "$1")" ]]; }

cmd_up() {
  cargar_env
  # Un puerto que ya usa este mismo entorno no está ocupado por otro: así `up` reconstruye con la API encendida.
  if ! corriendo db; then verificar_puerto "${DB_PORT:-5432}" DB_PORT; fi
  if ! corriendo imagenes; then verificar_puerto "${IMAGES_PORT:-8080}" IMAGES_PORT; fi
  if [[ -f "$BACKEND/Dockerfile" ]]; then
    if ! corriendo api; then verificar_puerto "${API_PORT:-8000}" API_PORT; fi
    dc up -d --build
  else
    echo "aviso: falta backend/Dockerfile; se levanta solo la base"
    dc up -d db imagenes
  fi
  esperar_db
}

cmd_down() { dc down; }

ejecutar_sql_backend() {
  local archivos=()
  [[ -d "$SQL_BACKEND" ]] && mapfile -t archivos < <(find "$SQL_BACKEND" -maxdepth 1 -name '[0-9][0-9]-*.sql' | sort)
  if (( ${#archivos[@]} == 0 )); then
    echo "aviso: no hay SQL en backend/db/; se crearon solo la base, los esquemas y los usuarios"
    return 0
  fi
  for archivo in "${archivos[@]}"; do
    local clave rol
    # La línea `-- usuario: <clave>` nombra el rol de forma lógica (carga, app, sql_lector); el nombre real sale del .env.
    clave="$(sed -nE '1,5s/^-- usuario: *([a-z_]+).*/\1/p' "$archivo" | head -1)"
    rol="$(nombre_de_usuario "${clave:-carga}")"
    echo "ejecutando $(basename "$archivo") como $rol"
    # Los nombres de los demás usuarios se pasan como variables de psql (:"app_user", :"sql_lector_user"...).
    dc exec -T db psql -v ON_ERROR_STOP=1 -q -U "$rol" -d "$DB_NAME" \
      -v admin_user="$DB_ADMIN_USER" -v carga_user="$DB_CARGA_USER" \
      -v app_user="$DB_APP_USER" -v sql_lector_user="$DB_SQL_LECTOR_USER" < "$archivo" \
      || fallar "falló $(basename "$archivo")"
  done
}

cmd_init() {
  cargar_env
  corriendo db || fallar "la base no está corriendo; ejecuta ./dev.sh up"
  dc exec -T \
    -e DB_NAME="$DB_NAME" -e DB_ADMIN_USER="$DB_ADMIN_USER" \
    -e DB_CARGA_USER="$DB_CARGA_USER" -e DB_CARGA_PASSWORD="$DB_CARGA_PASSWORD" \
    -e DB_APP_USER="$DB_APP_USER" -e DB_APP_PASSWORD="$DB_APP_PASSWORD" \
    -e DB_SQL_LECTOR_USER="$DB_SQL_LECTOR_USER" -e DB_SQL_LECTOR_PASSWORD="$DB_SQL_LECTOR_PASSWORD" \
    db bash -s < "$AQUI/init/00-init.sh"
  ejecutar_sql_backend
}

cmd_reset() {
  read -r -p "Esto borra todos los datos locales. Escribe «borrar» para continuar: " respuesta
  [[ "$respuesta" == borrar ]] || { echo "cancelado: no se borró nada"; return 0; }
  dc down -v
  cmd_up
  cmd_init
}

cmd_psql() {
  cargar_env
  dc exec db psql -U "${1:-$DB_ADMIN_USER}" -d "$DB_NAME"
}

cmd_logs() { dc logs -f --tail 100 "$@"; }

cmd_estado() {
  dc ps -a --format 'table {{.Service}}\t{{.Status}}\t{{.Ports}}'
}

# Construye la imagen y la revisa con Trivy: falla si hay vulnerabilidades graves con arreglo disponible.
cmd_scan() {
  command -v trivy >/dev/null || fallar "falta trivy: instálalo (https://trivy.dev) y vuelve a ejecutar ./dev.sh scan"
  docker build -t romantex-api:local "$BACKEND"
  trivy image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 romantex-api:local
  trivy config --severity HIGH,CRITICAL --exit-code 1 "$BACKEND/Dockerfile"
}

# Construye la imagen para ARM64 (el destino de AWS); en un equipo x86 necesita emulación (binfmt) instalada.
cmd_build-arm64() {
  if [[ ! -e /proc/sys/fs/binfmt_misc/qemu-aarch64 ]]; then
    echo "falta la emulación ARM64; instálala una vez (pide privilegios):" >&2
    echo "  docker run --privileged --rm tonistiigi/binfmt --install arm64" >&2
    exit 1
  fi
  docker buildx build --platform linux/arm64 --load -t romantex-api:arm64 "$BACKEND"
}

uso() {
  echo "uso: ./dev.sh {up|down|init|reset|psql [usuario]|logs [servicio]|estado|scan|build-arm64}"
  exit 1
}

comando="${1:-}"
[[ -n "$comando" ]] && shift
case "$comando" in
  up|down|init|reset|psql|logs|estado|scan|build-arm64) "cmd_$comando" "$@" ;;
  *) uso ;;
esac
