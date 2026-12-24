#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

mkdir -p results/5g

docker run -d \
  --name nr_ue_unauthorized \
  --network docker_open5gs_default \
  --ip 172.22.0.40 \
  --cap-add NET_ADMIN \
  --device /dev/net/tun \
  --env-file lab/upstream/.env \
  -e COMPONENT_NAME=ueransim-ue \
  -e UE1_IMSI=001011234567999 \
  -e NR_UE_IP=172.22.0.40 \
  -v "$(pwd)/lab/upstream/ueransim:/mnt/ueransim" \
  -it docker_ueransim

sleep 15

docker logs nr_ue_unauthorized 2>&1 \
  | tee results/5g/ue_unauthorized.log

docker logs amf --tail 100 \
  > results/5g/amf_unauthorized.log 2>&1

docker exec nr_ue_unauthorized ip addr \
  | tee results/5g/unauthorized_interfaces.txt
