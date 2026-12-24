#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/upstream"
docker compose -f sa-deploy.yaml ps > ../../results/core_status.txt
docker logs nr_gnb > ../../results/gnb.log 2>&1
docker logs nr_ue > ../../results/ue.log 2>&1
docker exec nr_ue ip addr > ../../results/ue_interfaces.txt
