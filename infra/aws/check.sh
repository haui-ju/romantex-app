#!/usr/bin/env bash
# Solo lectura: lista lo etiquetado y avisa si queda algo que cobra por hora (sale con código 1).
set -euo pipefail
# shellcheck source=lib/common.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

load_config

step "recursos con project=romantex"
aws resourcegroupstaggingapi get-resources --tag-filters Key=project,Values=romantex \
  --query 'ResourceTagMappingList[].ResourceARN' --output text | tr '\t' '\n' | sed -E 's/:[0-9]{12}:/:<cuenta>:/' | sort

# Se pregunta a cada servicio: el índice de etiquetas tarda en olvidar lo borrado.
hourly=0
report() {
  local label="$1" found="$2"
  [[ -z "$found" || "$found" == None ]] && return 0
  echo "$label: $found"
  hourly=1
}
step "recursos que cobran por hora"
report "base de datos" "$(aws rds describe-db-instances --query "DBInstances[?DBInstanceIdentifier=='romantex'].DBInstanceIdentifier" --output text)"
report "balanceadores" "$(aws elbv2 describe-load-balancers --query 'LoadBalancers[].LoadBalancerName' --output text)"
report "NAT Gateway" "$(aws ec2 describe-nat-gateways --filter Name=state,Values=pending,available --query 'NatGateways[].NatGatewayId' --output text)"
report "IP elásticas" "$(aws ec2 describe-addresses --query 'Addresses[].PublicIp' --output text)"
if [[ -n "$(aws ecs describe-clusters --clusters romantex --query "clusters[?status=='ACTIVE'].clusterName" --output text)" ]]; then
  report "tareas en ejecución" "$(aws ecs list-tasks --cluster romantex --query 'length(taskArns)' --output text | grep -v '^0$' || true)"
fi
if (( hourly )); then
  echo "aviso: hay recursos consumiendo créditos; ./down.sh los apaga"
  exit 1
fi
echo "ninguno"
