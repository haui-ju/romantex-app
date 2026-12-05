#!/usr/bin/env bash
# Publica el sitio exportado (frontend/out) en el bucket y vacía la caché de CloudFront. Se puede repetir.
set -euo pipefail
# shellcheck source=lib/common.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

load_config
out="$APP_DIR/frontend/out"
[[ -f "$out/index.html" ]] || fail "falta $out: construye el frontend con pnpm build"
confirm "El sitio quedará público en internet"

bucket="$(stack_output "$BASE_STACK" SiteBucketName)"
# Sin --delete: en el bucket también viven imagenes/ y config.json. El config.json del build es el local: no se sube.
# Los archivos de _next llevan su huella en el nombre; el resto se revalida en cada visita.
aws s3 sync "$out/_next" "s3://$bucket/_next" --cache-control "public, max-age=31536000, immutable" --only-show-errors
aws s3 sync "$out" "s3://$bucket" --exclude "config.json" --exclude "_next/*" --cache-control "no-cache" --only-show-errors
aws cloudfront create-invalidation --distribution-id "$(stack_output "$BASE_STACK" DistributionId)" --paths "/*" >/dev/null
echo "Sitio: $(stack_output "$BASE_STACK" SiteUrl)"
