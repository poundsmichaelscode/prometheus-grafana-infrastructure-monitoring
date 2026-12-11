# Local deployment and assignment evidence

**Author:** Olayenikan Michael  
**Capture date:** 11 December 2026  
**Environment:** Docker Desktop on macOS, Linux VM/container metrics.  
**AWS:** Deployment deferred; no EC2 monitoring is evidenced here.

## Runtime validation

Docker Compose configuration validation exited without errors on the operator’s Mac. Six services were reported started: Prometheus, Grafana, Node Exporter, Blackbox Exporter, Alertmanager and the webhook receiver. Prometheus displayed three healthy scrape targets. Grafana 12.1.0 authentication was verified via `/api/user` and the screenshots show live resource metrics.

| Assignment requirement | Evidence |
|---|---|
| Install Prometheus and Grafana | Local startup, target health, authenticated Grafana UI |
| Visualise CPU, memory, disk and network I/O | Infrastructure Overview and Linux Server Monitoring captures |
| Submit dashboard screenshots | Genuine screenshots below |
| Submit Prometheus configuration | [prometheus.yml](../monitoring/prometheus/prometheus.yml), [alert rules](../monitoring/prometheus/alert_rules.yml), [local targets](../monitoring/prometheus/) |
| Cloud infrastructure monitoring | AWS Terraform and Ansible prepared; live cloud deployment deferred |

## Screenshot evidence

### 01. Prometheus target health

All three scrape jobs report UP: node, prometheus and tcp_probe. The TCP probe scrape status alone does not prove its target is reachable.

![Prometheus target health](../screenshots/01-prometheus-targets.png)

### 02. Grafana home

Authenticated Grafana session; this is interface evidence only.

![Grafana home](../screenshots/02-grafana-home.png)

### 03. Provisioned dashboards

Infrastructure Overview, Linux Server Monitoring and Prometheus Health are listed.

![Provisioned dashboards](../screenshots/03-dashboard-library.png)

### 04. Infrastructure overview — availability

One configured and healthy Linux target, 100% current target availability, and one successful TCP probe. The red 100% display is a cosmetic threshold error in the captured version.

![Infrastructure overview — availability](../screenshots/04-infrastructure-overview.png)

### 05. Infrastructure overview — resource metrics

CPU, memory, disk and network throughput contain live time-series data.

![Infrastructure overview — resource metrics](../screenshots/05-infrastructure-resources.png)

### 06. Linux CPU and memory

CPU usage drops from roughly 90% to around 5%; memory remains near 20%; idle CPU, load, capacity and swap panels also contain data.

![Linux CPU and memory](../screenshots/06-linux-cpu-memory.png)

### 07. Linux disk and network

Disk usage, capacity, disk I/O and per-interface network traffic are visible. Root filesystem utilisation is roughly 17%.

![Linux disk and network](../screenshots/07-linux-disk-network.png)

### 08. Linux uptime and network health

Network error counters are near zero, uptime increases and the exporter availability series is 1.

![Linux uptime and network health](../screenshots/08-linux-uptime-network.png)

### 09. Grafana Explore

Prometheus is selected but no query is entered; the No data message is not a failed scrape or a successful query test.

![Grafana Explore](../screenshots/09-grafana-explore.png)

### 10. Grafana Alerting interface

The Grafana-managed alerting landing page is accessible. It does not establish Prometheus rule firing or Alertmanager delivery.

![Grafana Alerting interface](../screenshots/10-grafana-alerting.png)

## Remaining validation

- Open the Prometheus Health dashboard and capture its live panels; its presence is verified but its panels are not shown in these captures.
- Execute the smoke test and end-to-end alert delivery test. Grafana’s alerting landing page is not evidence of a delivered alert.
- Capture a fresh Infrastructure Overview after the availability colour correction.
- Perform native Terraform and Ansible checks, CI and AWS deployment separately.

Screenshots are original operator-provided captures, not simulated data. The browser chrome and other open tabs are visible; review them before publishing publicly.
