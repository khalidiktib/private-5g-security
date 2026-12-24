#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bash check.sh
if [ ! -d upstream/.git ]; then git clone --depth 1 https://github.com/herlesupreeth/docker_open5gs.git upstream; fi
cd upstream
git rev-parse HEAD | tee ../../results/upstream_commit.txt
for image in docker_open5gs docker_ueransim; do
  docker pull "ghcr.io/herlesupreeth/$image:master"
  docker tag "ghcr.io/herlesupreeth/$image:master" "$image:latest"
  docker image inspect "$image:latest" --format '{{json .RepoDigests}}'
done | tee ../../results/images.txt
# Inspect upstream configuration before starting any privileged service.
docker compose -f sa-deploy.yaml config --services
