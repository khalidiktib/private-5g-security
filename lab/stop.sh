#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/upstream"
for f in nr-ue.yaml nr-gnb.yaml sa-deploy.yaml; do docker compose -f "$f" down; done
