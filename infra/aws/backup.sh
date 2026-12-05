#!/usr/bin/env bash
# Respalda la base desde una tarea dentro de la VPC (S3) y descarga una copia a backups/.
set -euo pipefail
# shellcheck source=lib/common.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

load_config
stack_exists "$DATA_STACK" || fail "la base no está encendida: no hay nada que respaldar"
confirm "Se respaldará la base"

started="$(date -u +%Y-%m-%dT%H:%M:%S)"
run_task ops backup

bucket="$(stack_output "$BASE_STACK" BackupBucketName)"
read -r size modified < <(aws s3api head-object --bucket "$bucket" --key latest.dump \
  --query '[ContentLength, LastModified]' --output text) || fail "no existe latest.dump en S3"
(( size > 0 )) || fail "latest.dump está vacío"
[[ "$(date -u -d "$modified" +%Y-%m-%dT%H:%M:%S)" > "$started" ]] || fail "latest.dump es anterior a este respaldo"

mkdir -p "$AWS_DIR/backups"
copy="$AWS_DIR/backups/romantex-$(date -u +%Y%m%d-%H%M).dump"
aws s3 cp "s3://$bucket/latest.dump" "$copy" --only-show-errors
echo "respaldo en S3 ($size bytes) y copia en $copy"
