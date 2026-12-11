#!/usr/bin/env bash
# Run ONLY against the disposable local stack, never production.
set -euo pipefail
cd "$(dirname "$0")/.."
compose=(docker compose -f docker/docker-compose.yml -f docker/docker-compose.local.yml)
trap '"${compose[@]}" start node-exporter >/dev/null' EXIT
start=$(date -u '+%Y-%m-%dT%H:%M:%SZ')
"${compose[@]}" stop node-exporter
for attempt in $(seq 1 40); do
  if "${compose[@]}" logs --since "$start" --no-color webhook | grep -E '"status": "firing".*"alertname": "ServerUnreachable"' >/dev/null; then
    echo 'PASS: Alertmanager delivered ServerUnreachable to the webhook after stopping local exporter.'
    exit 0
  fi
  sleep 5
done
echo 'FAIL: notification not observed' >&2
exit 1
