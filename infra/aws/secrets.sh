#!/usr/bin/env bash
# Sube a SSM (SecureString) las contraseñas de la base y la configuración de aws/.env. Se puede repetir.
set -euo pipefail
# shellcheck source=lib/common.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"
# shellcheck source=lib/parameters.sh
source "$AWS_DIR/lib/parameters.sh"

load_config
confirm "Se guardarán los secretos en SSM"

# Las contraseñas se crean una sola vez: cambiarlas dejaría la base restaurada sin acceso.
for role in admin carga app sql_lector; do
  if parameter_exists "/romantex/db/$role"; then
    echo "/romantex/db/$role ya existe: se conserva"
  else
    put_secret "/romantex/db/$role" "$(openssl rand -hex 24)"
  fi
done

[[ -n "${OPENAI_API_KEY:-}" ]] || fail "falta OPENAI_API_KEY en aws/.env"
put_secret /romantex/openai_api_key "$OPENAI_API_KEY"
for name in ROUTER_MODEL SQL_MODEL ANSWER_MODEL EMBEDDING_MODEL MODERATION_MODEL WHATSAPP_NUMBER; do
  [[ -n "${!name:-}" ]] || fail "falta $name en aws/.env"
  put_secret "/romantex/config/$name" "${!name}"
done
