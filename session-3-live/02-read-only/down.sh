#!/usr/bin/env bash
# down.sh -- stop and remove the lab container s3live; touches nothing else.
# Run it from this folder: bash down.sh   (safe to run when there is nothing to remove)
set -euo pipefail
NAME=s3live

command -v docker >/dev/null 2>&1 || {
  echo "missing tool: docker. Install Docker Desktop, then run this again."
  exit 2
}
docker info >/dev/null 2>&1 || {
  echo "docker is not running. Start Docker Desktop, then run this again."
  exit 2
}

if [ -z "$(docker ps -aq -f "name=^/${NAME}$")" ]; then
  echo "nothing to remove: no container ${NAME}"
else
  docker rm -f "$NAME" >/dev/null
  echo "removed container ${NAME}"
fi
echo "OK: down"
