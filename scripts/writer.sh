#!/usr/bin/env bash
# usage: scripts/writer.sh TAG OUTFILE   - creates a task every ~0.2s, logs "time http_code name"
HOST=${HOST:-taskflow.localtest.me}; PORT=${PORT:-8443}
n=0
while true; do
  n=$((n+1)); name="$1-$n"
  code=$(curl -ks -o /dev/null -w '%{http_code}' -m 5 --resolve "$HOST:$PORT:127.0.0.1" -X POST -H 'Content-Type: application/json' -d "{\"title\":\"$name\"}" "https://$HOST:$PORT/tasks")
  printf '%s %s %s\n' "$(date +%T.%3N)" "$code" "$name"
  sleep 0.2
done >> "$2"
