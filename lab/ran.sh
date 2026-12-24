#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/upstream"
docker compose -f nr-gnb.yaml up -d --no-build
docker compose -f nr-ue.yaml up -d --no-build
