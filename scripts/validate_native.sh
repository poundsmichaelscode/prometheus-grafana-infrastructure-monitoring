#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
terraform -chdir=infrastructure/terraform fmt -check -recursive
terraform -chdir=infrastructure/terraform init -backend=false -input=false
terraform -chdir=infrastructure/terraform validate
(cd ansible && ansible-playbook -i 'localhost,' playbooks/site.yml --syntax-check)
python scripts/validate_static.py
python -m unittest discover -s tests -v
export GRAFANA_ADMIN_PASSWORD="${GRAFANA_ADMIN_PASSWORD:-validation-only-password-12345}"
compose=(docker compose -f docker/docker-compose.yml -f docker/docker-compose.local.yml)
"${compose[@]}" config --quiet
"${compose[@]}" run --rm --no-deps --entrypoint /bin/promtool prometheus check config /etc/prometheus/prometheus.yml
"${compose[@]}" run --rm --no-deps --entrypoint /bin/promtool prometheus check rules /etc/prometheus/alert_rules.yml
"${compose[@]}" run --rm --no-deps --entrypoint /bin/amtool alertmanager check-config /etc/alertmanager/alertmanager.yml
# Evaluate PromQL against declared synthetic unit-test fixtures (not deployment evidence).
docker run --rm -v "$PWD/monitoring/prometheus:/etc/prometheus:ro" -v "$PWD/tests:/tests:ro" -w /tests --entrypoint /bin/promtool prom/prometheus:v3.5.0 test rules alert_rules.test.yml
