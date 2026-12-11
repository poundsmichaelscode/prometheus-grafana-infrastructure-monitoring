# AWS deployment (future stage)

Install AWS CLI, Terraform, Ansible and Git. Configure AWS credentials locally with appropriate EC2, IAM and VPC permissions. Never commit keys. Create an SSH key if needed and verify your public IP. Review the plan before applying.

```bash
aws sts get-caller-identity
cd infrastructure/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit admin_cidr and ssh_public_key with your actual IPv4 /32 and public key.
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=lab.tfplan
terraform apply lab.tfplan
mkdir -p ../../ansible/inventory
terraform output -json ansible_inventory > ../../ansible/inventory/generated.json
cd ../..
export GRAFANA_ADMIN_PASSWORD="$(openssl rand -hex 24)"
cd ansible
ansible-playbook -i inventory/generated.json playbooks/site.yml --private-key ~/.ssh/id_ed25519
```
Verify SSH host keys through a trusted channel before accepting them; do not disable host key checking. Keep the generated password securely. Obtain the monitoring IP using `terraform -chdir=infrastructure/terraform output -raw monitoring_public_ip` from the repository root. Start an SSH tunnel in a separate terminal:

```bash
ssh -i ~/.ssh/id_ed25519 -N -L 3000:127.0.0.1:3000 -L 9090:127.0.0.1:9090 -L 9093:127.0.0.1:9093 ubuntu@MONITORING_PUBLIC_IP
```
From the project root, run `EXPECTED_NODE_COUNT=2 python3 scripts/smoke.py` with the same password exported. File-based discovery is generated from Terraform inventory by Ansible; native AWS EC2 API discovery is not implemented. Reapply the playbook after adding hosts. Do not run the local failure script against AWS. The SSH tunnel protects browser traffic without public HTTPS endpoints.
