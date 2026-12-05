#!/usr/bin/env bash
# Parámetros de SSM. El valor viaja por la entrada estándar: no queda en la lista de procesos ni en la salida.

parameter_exists() { aws ssm get-parameter --name "$1" >/dev/null 2>&1; }

parameter_value() { aws ssm get-parameter --name "$1" --with-decryption --query Parameter.Value --output text; }

put_secret() {
  printf '%s' "$2" | aws ssm put-parameter --name "$1" --type SecureString --overwrite --value file:///dev/stdin >/dev/null
  aws ssm add-tags-to-resource --resource-type Parameter --resource-id "$1" --tags Key=project,Value=romantex
  echo "$1 guardado"
}
