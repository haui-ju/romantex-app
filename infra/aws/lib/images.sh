#!/usr/bin/env bash
# Imágenes en ECR con una etiqueta que sale del contenido: si el código no cambió, no se reconstruye.

# content_tag <ruta>...: huella de esos archivos, con rutas relativas a project/app.
content_tag() {
  (cd "$APP_DIR" && find "$@" -type f -not -path '*/__pycache__/*' -print0 | LC_ALL=C sort -z |
    xargs -0 sha256sum | sha256sum | cut -c1-16)
}

api_tag() { content_tag backend/{Dockerfile,.dockerignore,pyproject.toml,uv.lock,app,behavior-agent}; }

tasks_tag() {
  content_tag infra/aws/tasks backend/{pyproject.toml,uv.lock,app,db} data/salida/sql \
    infra/local/init/00-init.sh infra/shared/backend-sql.sh
}

# publish_image <uri del repositorio> <etiqueta> <argumentos de docker build...>
# FORCE_BUILD=si publica aunque no haya cambios (para recoger parches de la imagen base), con una etiqueta nueva.
publish_image() {
  local repository="$1" tag="$2"
  shift 2
  if aws ecr describe-images --repository-name "${repository#*/}" --image-ids "imageTag=$tag" >/dev/null 2>&1; then
    echo "${repository#*/}:$tag ya está en ECR: sin cambios, no se reconstruye"
    return 0
  fi
  docker buildx build --platform linux/arm64 --provenance=false --push -t "$repository:$tag" "$@"
}
