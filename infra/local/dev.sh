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

db_corriendo() { [[ -n "$(dc ps --status running --format '{{.Service}}' db)" ]]; }

cmd_up() {
  cargar_env
  if ! db_corriendo; then verificar_puerto "${DB_PORT:-5432}" DB_PORT; fi
  if [[ -f "$BACKEND/Dockerfile" ]]; then
    verificar_puerto "${API_PORT:-8000}" API_PORT
    dc up -d --build
  else
    echo "aviso: falta backend/Dockerfile; se levanta solo la base"
    dc up -d db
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
    local usuario
    usuario="$(sed -nE '1,5s/^-- usuario: *([a-z_]+).*/\1/p' "$archivo" | head -1)"
    echo "ejecutando $(basename "$archivo") como ${usuario:-carga}"
    dc exec -T db psql -v ON_ERROR_STOP=1 -q -U "${usuario:-carga}" -d romantex < "$archivo" \
      || fallar "falló $(basename "$archivo")"
  done
}

cmd_init() {
  cargar_env
  db_corriendo || fallar "la base no está corriendo; ejecuta ./dev.sh up"
  dc exec -T \
    -e DB_CARGA_PASSWORD="$DB_CARGA_PASSWORD" \
    -e DB_APP_PASSWORD="$DB_APP_PASSWORD" \
    -e DB_SQL_LECTOR_PASSWORD="$DB_SQL_LECTOR_PASSWORD" \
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

cmd_psql() { dc exec db psql -U "${1:-admin}" -d romantex; }

cmd_logs() { dc logs -f --tail 100 "$@"; }

cmd_estado() {
  dc ps -a --format 'table {{.Service}}\t{{.Status}}\t{{.Ports}}'
}

uso() {
  echo "uso: ./dev.sh {up|down|init|reset|psql [usuario]|logs [servicio]|estado}"
  exit 1
}

comando="${1:-}"
[[ -n "$comando" ]] && shift
case "$comando" in
  up|down|init|reset|psql|logs|estado) "cmd_$comando" "$@" ;;
  *) uso ;;
esac
