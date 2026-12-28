#!/usr/bin/env bash
# usage: scripts/probe.sh OUTFILE   - one request every ~0.1s through the ingress, logs "time http_code"
HOST=${HOST:-taskflow.localtest.me}; PORT=${PORT:-8443}
while true; do
  code=$(curl -ks -o /dev/null -w '%{http_code}' -m 5 --resolve "$HOST:$PORT:127.0.0.1" "https://$HOST:$PORT/tasks?done=true")
  printf '%s %s\n' "$(date +%T.%3N)" "$code"
  sleep 0.1
done >> "$1"
