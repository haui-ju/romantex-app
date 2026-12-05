#!/usr/bin/env bash
# Respalda y, solo si el respaldo terminó bien, elimina la API y la base. Lo permanente se conserva.
set -euo pipefail
# shellcheck source=lib/common.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

load_config
confirm "Se eliminarán la API y la base de datos (antes se respalda)" borrar
export CONFIRMED=si

# Si el respaldo falla, `set -e` detiene el script aquí y no se elimina nada.
if stack_exists "$DATA_STACK"; then
  "$AWS_DIR/backup.sh"
fi
delete_stack "$API_STACK"
delete_stack "$DATA_STACK"
"$AWS_DIR/check.sh"
