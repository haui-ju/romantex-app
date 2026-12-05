#!/usr/bin/env bash
# Abre localhost:<puerto> hacia RDS a través de una tarea puente, sin hacer pública la base. Ctrl+C lo cierra.
set -euo pipefail
# shellcheck source=lib/common.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

load_config
local_port="${1:-15432}"
command -v session-manager-plugin >/dev/null ||
  fail "falta session-manager-plugin (en Arch: yay -S aws-session-manager-plugin)"
stack_exists "$DATA_STACK" || fail "la base no está encendida: ./up.sh"

cluster="$(stack_output "$BASE_STACK" ClusterName)"
host="$(stack_output "$DATA_STACK" DatabaseHost)"
network="awsvpcConfiguration={subnets=[$(stack_output "$BASE_STACK" PublicSubnets)],securityGroups=[$(stack_output "$BASE_STACK" TaskSecurityGroup)],assignPublicIp=ENABLED}"

step "encendiendo la tarea puente"
task="$(aws ecs run-task --cluster "$cluster" --task-definition "$(stack_output "$DATA_STACK" BridgeTaskArn)" \
  --launch-type FARGATE --network-configuration "$network" --enable-execute-command \
  --tags key=project,value=romantex --query 'tasks[0].taskArn' --output text)"
[[ "$task" != None ]] || fail "no se pudo lanzar la tarea puente"
close() {
  echo
  aws ecs stop-task --cluster "$cluster" --task "$task" --reason "tunel cerrado" >/dev/null && echo "tarea puente apagada"
}
trap close EXIT
aws ecs wait tasks-running --cluster "$cluster" --tasks "$task" || fail "la tarea puente no arrancó"

# El agente que atiende las sesiones tarda unos segundos más que la tarea.
for _ in $(seq 1 30); do
  agent="$(aws ecs describe-tasks --cluster "$cluster" --tasks "$task" \
    --query 'tasks[0].containers[0].managedAgents[0].lastStatus' --output text)"
  [[ "$agent" == RUNNING ]] && break
  sleep 3
done
[[ "$agent" == RUNNING ]] || fail "el agente de sesiones no quedó listo"
runtime="$(aws ecs describe-tasks --cluster "$cluster" --tasks "$task" --query 'tasks[0].containers[0].runtimeId' --output text)"

echo
echo "En DBeaver: host localhost, puerto $local_port, base $DB_NAME, usuario $DB_ADMIN_USER, SSL requerido."
echo "Contraseña: aws ssm get-parameter --profile $AWS_PROFILE --region $AWS_REGION --name /romantex/db/admin --with-decryption --query Parameter.Value --output text"
echo "Deja esta ventana abierta; Ctrl+C cierra el túnel."
aws ssm start-session --target "ecs:${cluster}_${task##*/}_${runtime}" \
  --document-name AWS-StartPortForwardingSessionToRemoteHost \
  --parameters "host=$host,portNumber=5432,localPortNumber=$local_port"
