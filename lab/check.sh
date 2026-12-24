#!/usr/bin/env bash
set -euo pipefail
docker info >/dev/null
docker compose version
[ -c /dev/net/tun ]
python3 -c 'import socket; s=socket.socket(socket.AF_INET,socket.SOCK_STREAM,132); s.close(); print("SCTP OK")'
