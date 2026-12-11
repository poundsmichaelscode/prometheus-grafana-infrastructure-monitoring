# Metrics and alerting

| Metric | PromQL approach |
|---|---|
| CPU % | `100 * (1 - avg by(instance)(rate(node_cpu_seconds_total{job="node",mode="idle"}[5m])))` |
| Memory % | `100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)` |
| Disk % | `100 * (1 - node_filesystem_avail_bytes / node_filesystem_size_bytes)` (dashboards filter pseudo filesystems) |
| Network RX bytes/s | `rate(node_network_receive_bytes_total{job="node",device!="lo"}[5m])` |
| Availability | `up{job="node"}` |
| Uptime | `node_time_seconds - node_boot_time_seconds` |

CPU counters are converted to per-second rates before calculating busy time. Memory uses available rather than free RAM. Network counters are converted to throughput, not cumulative bytes. Disk usage measures space unavailable to unprivileged users.

| Alert | Warning | Critical | Hold |
|---|---|---|---|
| HighCPU | >75% | >90% | 5 min |
| HighMemory | >80% | >90% | 5 min |
| LowDiskSpace | <20% available | <10% available | 5 min |
| PrometheusTargetDown | up=0 | — | 1 min |
| ServerUnreachable | — | probe_success=0 | 1 min |
| NodeExporterUnavailable | — | exporter down, TCP probe succeeds | 1 min |
| NoNodeTargets | — | no configured scrape series | 1 min |

The built-in webhook is a lab notification channel, not a pager. It records firing/resolved labels in logs. Inhibition suppresses duplicate warning alerts when matching critical alerts fire. Test locally with `bash scripts/test_alert_delivery.sh` after starting Compose and exporting the password. For real external routing configure a supported receiver with secret injection and verify delivery separately. Prometheus cannot report its own total outage without an external observer.
