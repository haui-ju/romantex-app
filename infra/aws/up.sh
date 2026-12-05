#!/usr/bin/env bash
# Enciende todo: base permanente, imágenes, base de datos con datos, fotos y API. Se puede repetir.
set -euo pipefail
# shellcheck source=lib/common.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"
# shellcheck source=lib/parameters.sh
source "$AWS_DIR/lib/parameters.sh"
# shellcheck source=lib/images.sh
source "$AWS_DIR/lib/images.sh"

load_config
[[ -n "${BUDGET_EMAIL:-}" ]] || fail "falta BUDGET_EMAIL en aws/.env: sin alerta de presupuesto no se crea nada"
[[ -d "$APP_DIR/data/salida/imagenes" && -d "$APP_DIR/data/salida/sql" ]] || fail "falta data/salida: genera el catálogo"
confirm "Se crearán recursos que consumen créditos de AWS mientras estén encendidos"
export CONFIRMED=si

"$AWS_DIR/secrets.sh"

step "recursos permanentes"
deploy_stack "$BASE_STACK" base.yaml "BudgetEmail=$BUDGET_EMAIL" "BudgetLimitUsd=${BUDGET_LIMIT_USD:-10}"

step "imágenes ARM64 a ECR"
[[ -e /proc/sys/fs/binfmt_misc/qemu-aarch64 || "$(uname -m)" == aarch64 ]] ||
  fail "falta la emulación ARM64: docker run --privileged --rm tonistiigi/binfmt --install arm64"
api_repository="$(stack_output "$BASE_STACK" ApiRepositoryUri)"
tasks_repository="$(stack_output "$BASE_STACK" TasksRepositoryUri)"
aws ecr get-login-password | docker login --username AWS --password-stdin "${api_repository%%/*}"
suffix="$([[ "${FORCE_BUILD:-}" == si ]] && date -u +-%Y%m%d%H%M%S || true)"
api_image_tag="$(api_tag)$suffix"
tasks_image_tag="$(tasks_tag)$suffix"
publish_image "$api_repository" "$api_image_tag" "$APP_DIR/backend"
publish_image "$tasks_repository" "$tasks_image_tag" -f "$AWS_DIR/tasks/Dockerfile" "$APP_DIR"

step "base de datos"
deploy_stack "$DATA_STACK" database.yaml "TasksImage=$tasks_repository:$tasks_image_tag" "DbName=$DB_NAME" \
  "DbAdminUser=$DB_ADMIN_USER" "DbCargaUser=$DB_CARGA_USER" "DbAppUser=$DB_APP_USER" \
  "DbSqlReaderUser=$DB_SQL_LECTOR_USER"
host="$(stack_output "$DATA_STACK" DatabaseHost)"
put_secret /romantex/url/app "postgresql://$DB_APP_USER:$(parameter_value /romantex/db/app)@$host:5432/$DB_NAME"
put_secret /romantex/url/sql_lector \
  "postgresql://$DB_SQL_LECTOR_USER:$(parameter_value /romantex/db/sql_lector)@$host:5432/$DB_NAME"
run_task init init
run_task ops prepare

step "fotos del catálogo"
bucket="$(stack_output "$BASE_STACK" SiteBucketName)"
aws s3 sync "$APP_DIR/data/salida/imagenes" "s3://$bucket/imagenes" --cache-control "public, max-age=86400" --only-show-errors

step "API"
deploy_stack "$API_STACK" api.yaml "ApiImage=$api_repository:$api_image_tag"
endpoint="$(stack_output "$API_STACK" ApiEndpoint)"
api_url="https://${endpoint#https://}"

step "dirección de la API para el sitio"
printf '{"apiUrl": "%s"}\n' "$api_url" |
  aws s3 cp - "s3://$bucket/config.json" --content-type application/json --cache-control no-store
aws cloudfront create-invalidation --distribution-id "$(stack_output "$BASE_STACK" DistributionId)" \
  --paths /config.json >/dev/null

step "esperando a la API"
for _ in $(seq 1 60); do
  curl -sf -m 10 "$api_url/health" >/dev/null && break
  sleep 10
done
curl -sf -m 10 "$api_url/health" >/dev/null || fail "la API no responde en $api_url/health: revisa los logs"

echo
echo "API:   $api_url"
echo "Sitio: $(stack_output "$BASE_STACK" SiteUrl)"
echo "Al terminar: ./down.sh"
