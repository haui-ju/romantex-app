#!/usr/bin/env bash
# Lo que comparten los scripts de AWS: configuración, confirmación, pilas y tareas temporales.

AWS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_DIR="$(cd "$AWS_DIR/../.." && pwd)"
BASE_STACK=romantex-base
DATA_STACK=romantex-datos
API_STACK=romantex-api

fail() { echo "error: $*" >&2; exit 1; }
step() { echo; echo "== $*"; }

load_config() {
  [[ -f "$AWS_DIR/.env" ]] || fail "falta aws/.env: copia .env.example a .env y complétalo"
  set -a
  # shellcheck source=/dev/null
  source "$AWS_DIR/.env"
  set +a
  [[ -n "${AWS_PROFILE:-}" ]] || fail "falta AWS_PROFILE en aws/.env: el perfil se indica siempre, no hay uno por defecto"
  [[ -n "${AWS_REGION:-}" ]] || fail "falta AWS_REGION en aws/.env"
  export AWS_PAGER=""
  # Unas claves sueltas en el entorno ganarían al perfil: se quitan para no actuar sobre otra cuenta.
  unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN AWS_DEFAULT_PROFILE
}

# confirm <qué se va a hacer> [palabra]: muestra la cuenta y pide escribirla. CONFIRMED=si la omite (entre scripts).
confirm() {
  local account answer word="${2:-si}"
  [[ "${CONFIRMED:-}" == si ]] && return 0
  account="$(aws sts get-caller-identity --query Account --output text)" || fail "no hay acceso con el perfil $AWS_PROFILE"
  echo "perfil $AWS_PROFILE · cuenta $account · región $AWS_REGION"
  read -r -p "$1. Escribe «$word» para continuar: " answer
  [[ "$answer" == "$word" ]] || fail "cancelado: no se hizo nada"
}

stack_exists() { aws cloudformation describe-stacks --stack-name "$1" >/dev/null 2>&1; }

stack_output() {
  local value
  value="$(aws cloudformation describe-stacks --stack-name "$1" \
    --query "Stacks[0].Outputs[?OutputKey=='$2'].OutputValue" --output text)"
  [[ -n "$value" && "$value" != None ]] || fail "la pila $1 no tiene la salida $2"
  echo "$value"
}

# deploy_stack <pila> <plantilla> [Clave=Valor...]
deploy_stack() {
  local stack="$1" template="$2"
  shift 2
  if ! aws cloudformation deploy --stack-name "$stack" --template-file "$AWS_DIR/cloudformation/$template" \
    --capabilities CAPABILITY_IAM --tags project=romantex --no-fail-on-empty-changeset \
    ${1:+--parameter-overrides "$@"}; then
    aws cloudformation describe-stack-events --stack-name "$stack" --max-items 30 \
      --query "StackEvents[?contains(ResourceStatus,'FAILED')].[LogicalResourceId,ResourceStatusReason]" --output table >&2
    fail "no se pudo desplegar la pila $stack"
  fi
}

# delete_stacks <pila>...: pide todos los borrados primero y luego espera; así se hacen a la vez.
delete_stacks() {
  local stack deleting=()
  for stack in "$@"; do
    stack_exists "$stack" || continue
    step "eliminando la pila $stack"
    aws cloudformation delete-stack --stack-name "$stack"
    deleting+=("$stack")
  done
  for stack in "${deleting[@]}"; do
    aws cloudformation wait stack-delete-complete --stack-name "$stack" ||
      fail "la pila $stack no se pudo eliminar: revísala en la consola"
    echo "pila $stack eliminada"
  done
}

# run_task <init|ops> <orden>: lanza la tarea dentro de la VPC, muestra su log y falla si ella falla.
run_task() {
  local kind="$1" command="$2" definition cluster network arn id code
  definition="$(stack_output "$DATA_STACK" "$([[ $kind == init ]] && echo InitTaskArn || echo OpsTaskArn)")"
  cluster="$(stack_output "$BASE_STACK" ClusterName)"
  network="awsvpcConfiguration={subnets=[$(stack_output "$BASE_STACK" PublicSubnets)],securityGroups=[$(stack_output "$BASE_STACK" TaskSecurityGroup)],assignPublicIp=ENABLED}"
  step "tarea temporal: $command"
  arn="$(aws ecs run-task --cluster "$cluster" --task-definition "$definition" --launch-type FARGATE \
    --network-configuration "$network" --overrides "{\"containerOverrides\":[{\"name\":\"Main\",\"command\":[\"$command\"]}]}" \
    --tags key=project,value=romantex --query 'tasks[0].taskArn' --output text)"
  [[ "$arn" != None ]] || fail "no se pudo lanzar la tarea $command"
  aws ecs wait tasks-stopped --cluster "$cluster" --tasks "$arn" || fail "la tarea $command no terminó a tiempo: $arn"
  id="${arn##*/}"
  aws logs get-log-events --log-group-name "$(stack_output "$BASE_STACK" TasksLogGroupName)" \
    --log-stream-name "$kind/Main/$id" --start-from-head --query 'events[].message' --output text | tr '\t' '\n' || true
  code="$(aws ecs describe-tasks --cluster "$cluster" --tasks "$arn" --query 'tasks[0].containers[0].exitCode' --output text)"
  [[ "$code" == 0 ]] || fail "la tarea $command terminó con código $code"
}
