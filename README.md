# Cloud Infrastructure Monitoring and Observability

A reproducible infrastructure monitoring lab using AWS, Terraform, Ansible, Docker Compose, Prometheus, Grafana, Node Exporter, Blackbox Exporter and Alertmanager.

**Author:** Olayenikan Michael
**Submission status:** local monitoring demonstrated on 11 December 2026; CPU, memory, disk and network screenshots captured. AWS deployment, live alert delivery and remaining validation are pending.

## Problem and objectives
Infrastructure failures are difficult to diagnose without continuous telemetry. This project collects Linux resource metrics, visualises health and usage, and routes threshold-based alerts. The AWS design supports multiple Linux nodes; a portable local mode allows demonstration without incurring cloud charges.

## Architecture
```mermaid
flowchart LR
    U[Engineer] -->|Local browser or SSH tunnel| G[Grafana]
    G -->|PromQL| P[Prometheus]
    P -->|HTTP 9100| N1[Node Exporter: Linux node 1]
    P -->|HTTP 9100| N2[Node Exporter: Linux node 2]
    P --> B[Blackbox Exporter]
    B -->|TCP reachability| N1
    B -->|TCP reachability| N2
    P -->|Alerts| A[Alertmanager]
    A -->|Webhook| W[Internal notification log]
```
Terraform provisions a VPC, two public subnets in separate AZs, a dedicated monitoring EC2 host and two monitored EC2 hosts by default. Ansible installs exporters, renders private target lists and deploys the monitoring containers. SSH is restricted to the operator's IPv4 /32; metrics ingress is limited to the monitoring security group. Monitoring UI ports bind to loopback. The monitoring server is a single point of failure: this is an affordable lab, not an HA monitoring service.

## Quick start — local demonstration (no AWS required)
Prerequisites: Docker Desktop or Docker Engine with Compose v2; Python 3 for smoke testing; openssl.

```bash
cp .env.example .env
printf 'GRAFANA_ADMIN_PASSWORD=%s\n' "$(openssl rand -hex 24)" > .env
chmod 600 .env
set -a; source .env; set +a
docker compose --env-file .env -f docker/docker-compose.yml -f docker/docker-compose.local.yml up -d
docker compose --env-file .env -f docker/docker-compose.yml -f docker/docker-compose.local.yml ps
```
Open [Grafana](http://localhost:3000), [Prometheus targets](http://localhost:9090/targets) and [Alertmanager](http://localhost:9093). Grafana login is `admin`; password is in your local `.env`. Allow several minutes for the counter rates to accumulate, then select **Last 15 minutes** and open the automatically provisioned dashboards. On macOS, exporter metrics are from the Linux Docker VM/container context, not native macOS or EC2. The local environment contains one monitored exporter and is not evidence of multi-server AWS monitoring.

```bash
python3 scripts/smoke.py
# Optional: simulate a failure on the disposable local exporter only.
bash scripts/test_alert_delivery.sh
```
The failure test restores the exporter when it exits. In local mode the TCP probe checks exporter port 9100, so the simulated outage does not establish that an entire server failed. In AWS mode the TCP probe checks SSH port 22 separately.

## Dashboards
| Dashboard | Contents |
|---|---|
| Infrastructure Overview | Configured and healthy targets, availability, TCP probes, CPU, memory, disk, network |
| Linux Server Monitoring | Per-server CPU/idle/load, memory/swap, filesystem capacity, disk I/O, network traffic/errors, uptime and scrape health |
| Prometheus Health | Scrape duration/failures, target availability, ingestion, head series, block storage, rule and notification errors |

The three dashboards contain 29 panels. JSON exports are stored in `monitoring/grafana/dashboards/`. Provisioning uses the stable Prometheus datasource UID. Regenerate with `python3 scripts/generate_dashboards.py`.

## Prometheus and alerting
Prometheus scrapes every 15 seconds, evaluates rules every 15 seconds, discovers node targets through file-based discovery and monitors itself. Metrics persist in Docker volumes, with retention limited to 7 days or 5 GB, whichever is reached first. Blackbox probes independently test TCP reachability in cloud mode. See [PromQL and alerting](docs/alerting.md) for formulas and thresholds. Alertmanager sends real notifications to an internal HTTP receiver that logs alert labels; email/Slack delivery is not configured.

## AWS deployment (deferred)
See [deployment](docs/deployment.md) for Terraform and Ansible steps. No AWS credentials are required for the local demonstration. The AWS deployment and live cloud tests must be completed before claiming cloud monitoring was demonstrated.

## Testing and security
```bash
python3 -m pip install PyYAML Jinja2
python3 scripts/validate_static.py
python3 -m unittest discover -s tests -v
# Requires Terraform, Ansible, Docker and network access:
bash scripts/validate_native.sh
```
GitHub Actions is configured to run YAML lint, native validation, configuration/security scanning, live local smoke tests and an alert delivery test. See [validation evidence](docs/validation.md) for executed versus pending checks. No credentials or state are committed. IAM uses an SSM managed-instance role, disks are encrypted, IMDSv2 is required, and dashboard access remains local or via SSH tunnelling. The public subnet design avoids NAT gateway costs but is not a private-subnet production design.

## Costs, cleanup and troubleshooting
See [cost and cleanup](docs/cost-and-cleanup.md) and [troubleshooting](docs/troubleshooting.md). Local execution does not create AWS resources. Cloud charges are usage-dependent and should be checked before apply.

## Submission screenshots — local demonstration

Captured on 11 December 2026 from the running Docker Desktop Linux monitoring lab. These are real local metrics, not AWS EC2 metrics. The [annotated submission evidence](docs/submission-evidence.md) contains all ten screenshots, observations and outstanding checks.

### Prometheus target health — 3/3 UP
![Prometheus targets](screenshots/01-prometheus-targets.png)

### Grafana dashboard library
![Provisioned dashboards](screenshots/03-dashboard-library.png)

### Infrastructure Overview
![Live resource overview](screenshots/05-infrastructure-resources.png)

The recorded 100% target availability is healthy; its red colour was a cosmetic threshold issue in the captured version. The source dashboard now uses green at 100%, yellow at 80–99.99%, and red below 80%. The original screenshots are unchanged.

### CPU and memory
![Linux CPU and memory](screenshots/06-linux-cpu-memory.png)

### Disk and network I/O
![Linux disk and network](screenshots/07-linux-disk-network.png)

Additional captures: [availability](screenshots/04-infrastructure-overview.png), [uptime and network errors](screenshots/08-linux-uptime-network.png), [Grafana home](screenshots/02-grafana-home.png), [Explore](screenshots/09-grafana-explore.png), [Alerting interface](screenshots/10-grafana-alerting.png). Prometheus Health live panels, real alert delivery and AWS screenshots remain pending.

## References
- [Prometheus configuration](https://prometheus.io/docs/prometheus/latest/configuration/configuration/)
- [Grafana provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/)
- [Node Exporter](https://github.com/prometheus/node_exporter)
- [Alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/)
- [Terraform AWS provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [Ansible documentation](https://docs.ansible.com/)
