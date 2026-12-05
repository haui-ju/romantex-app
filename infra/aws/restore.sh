#!/usr/bin/env bash
# Reemplaza el contenido de la base encendida por el último respaldo de S3.
set -euo pipefail
# shellcheck source=lib/common.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

load_config
stack_exists "$DATA_STACK" || fail "la base no está encendida: ./up.sh ya restaura el último respaldo"
confirm "Se REEMPLAZARÁN los datos actuales por el último respaldo" restaurar
run_task ops restore
