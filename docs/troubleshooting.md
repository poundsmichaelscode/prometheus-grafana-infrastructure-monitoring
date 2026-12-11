# Troubleshooting

- Docker daemon unavailable: start Docker Desktop and run `docker info`.
- Port occupied: stop the conflicting local service or change the loopback port mappings and corresponding smoke-test URLs.
- Empty Grafana panels: verify Prometheus targets, query `up{job="node"}`, wait for samples, select a recent time range and check the datasource health.
- Local filesystem panels: exporter observes the Linux VM/container mount namespace; not all host mounts or devices appear.
- AWS exporter down: check systemd status, private address, security group ingress TCP 9100 and TCP 22 for the separate probe.
- Grafana login failure: initial password applies on first database creation; changing .env alone does not reset persisted credentials. Use Grafana's documented password-reset procedure.
- Notification missing: check Prometheus alerts, Alertmanager status and webhook container logs.
