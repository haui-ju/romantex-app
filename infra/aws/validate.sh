#!/usr/bin/env bash
# Revisa plantillas y scripts sin cuenta de AWS: cfn-lint, shellcheck y Trivy.
set -euo pipefail
# shellcheck source=lib/common.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

command -v trivy >/dev/null || fail "falta trivy (https://trivy.dev)"
cd "$AWS_DIR/.."

step "cfn-lint"
uv tool run cfn-lint -r us-east-2 -t aws/cloudformation/*.yaml

step "shellcheck"
mapfile -t scripts < <(find aws local shared -name '*.sh' | sort)
docker run --rm -v "$PWD:/mnt:ro" -w /mnt koalaman/shellcheck:stable -x -P SCRIPTDIR "${scripts[@]}"

step "Trivy (plantillas y Dockerfile de tareas)"
trivy config --quiet --severity HIGH,CRITICAL --exit-code 1 --ignorefile aws/.trivyignore aws
echo
echo "validación correcta"
