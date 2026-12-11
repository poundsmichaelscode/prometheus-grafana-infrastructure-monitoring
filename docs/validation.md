# Validation evidence — 2026-12-11

Executed in the build environment. These tests do not establish a live Prometheus/Grafana deployment.

## Offline structural validation (7 passed)
```text
test_alert_rules (__main__.ConfigTests.test_alert_rules) ... ok
test_cloud_inventory_templates (__main__.ConfigTests.test_cloud_inventory_templates) ... ok
test_dashboard_contract (__main__.ConfigTests.test_dashboard_contract) ... ok
test_dashboard_generation_reproducible (__main__.ConfigTests.test_dashboard_generation_reproducible) ... ok
test_no_public_monitoring_ports (__main__.ConfigTests.test_no_public_monitoring_ports) ... ok
test_scrape_jobs (__main__.ConfigTests.test_scrape_jobs) ... ok
test_yaml_and_json_parse (__main__.ConfigTests.test_yaml_and_json_parse) ... ok

----------------------------------------------------------------------
Ran 7 tests in 1.000s

OK
```

## HTTP webhook tests (3 passed)
```text
test_health (test_webhook.WebhookTests.test_health) ... 127.0.0.1 - - [11/Dec/2026 17:02:31] "GET /health HTTP/1.1" 200 -
ok
test_invalid_payload (test_webhook.WebhookTests.test_invalid_payload) ... 127.0.0.1 - - [11/Dec/2026 17:02:31] code 400, message Bad Request
127.0.0.1 - - [11/Dec/2026 17:02:31] "POST /alerts HTTP/1.1" 400 -
ok
test_notification_contract (test_webhook.WebhookTests.test_notification_contract) ... 127.0.0.1 - - [11/Dec/2026 17:02:32] "POST /alerts HTTP/1.1" 204 -
ok

----------------------------------------------------------------------
Ran 3 tests in 1.530s

OK
```

## Operator-side local runtime evidence — 2026-12-11

| Check | Result |
|---|---|
| Docker Compose config --quiet | Passed (operator terminal output) |
| Six monitoring containers started | Confirmed (operator terminal output) |
| Prometheus scrapes | 3/3 UP (target screenshot) |
| Grafana authentication | Passed (/api/user returned admin) |
| Dashboard provisioning | All three listed in Grafana |
| CPU, memory, disk, network and uptime | Live data visible in two dashboards |
| Local TCP probe | One successful probe visible in overview |
| Prometheus Health dashboard panels | Not yet captured |
| Actual alert firing and webhook delivery | Not yet verified end to end |

See [annotated screenshots](submission-evidence.md). Local evidence does not validate AWS deployment.

## Pending
Terraform native fmt/init/validate, Ansible syntax, promtool/amtool, full smoke script, live end-to-end alert routing, CI execution and AWS deployment.

Shell syntax: `bash -n` succeeded for both shell scripts in the build environment.
