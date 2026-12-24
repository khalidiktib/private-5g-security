#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/upstream"

docker compose -f sa-deploy.yaml up -d --no-build \
    mongo nrf scp nssf pcf udm udr ausf bsf amf smf webui upf

docker compose -f sa-deploy.yaml ps
