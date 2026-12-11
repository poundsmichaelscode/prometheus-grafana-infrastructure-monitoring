# Cost and cleanup

Local mode does not use AWS. The proposed cloud lab has one t3.small and two t3.micro instances, 40 GiB total gp3 storage, three public IPv4 addresses, and no NAT gateway or load balancer. Costs depend on region, runtime, storage, IP usage, egress and credits; do not assume the free tier applies. Use the official [AWS calculator](https://calculator.aws/) before deploying. Stop resources when not needed; stopped instances can still incur storage and other charges. For full teardown after saving evidence, run `terraform -chdir=infrastructure/terraform destroy` and check the AWS console for leftovers. Root volumes are deleted on termination. Keep backups outside the lab if needed.

Local shutdown (retain metrics):
```bash
docker compose --env-file .env -f docker/docker-compose.yml -f docker/docker-compose.local.yml down
```
To remove disposable volumes, add `-v` (destructive; save evidence first).
