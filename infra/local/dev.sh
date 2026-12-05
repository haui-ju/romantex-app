#!/usr/bin/env bash
set -euo pipefail

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$AQUI/../../backend"
SQL_BACKEND="$BACKEND/db"
# shellcheck source=../shared/backend-sql.sh
source "$AQUI/../shared/backend-sql.sh"

dc() { docker compose -f "$AQUI/docker-compose.yml" --profile api "$@"; }
fallar() { echo "error: $*" >&2; exit 1; }

cargar_env() {
  [[ -f "$AQUI/.env" ]] || fallar "falta local/.env: copia .env.example a .env y completa los valores (cp .env.example .env)"
  set -a
  source "$AQUI/.env"
  set +a
}

puerto_ocupado() { grep -q LISTEN <<<"$(ss -ltn "sport = :$1")"; }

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

psql_en_db() {
  local variables=()
  mapfile -t variables < <(role_variables)
  dc exec -T db psql -v ON_ERROR_STOP=1 -q -U "$1" -d "$DB_NAME" "${variables[@]}"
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
  run_backend_sql "$SQL_BACKEND" psql_en_db || exit 1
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
