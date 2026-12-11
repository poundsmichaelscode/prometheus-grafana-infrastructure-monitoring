output "ansible_inventory" {
  description = "JSON inventory; write with terraform output -json ansible_inventory."
  value       = {
    all = {
      vars     = { ansible_user = "ubuntu" }
      children = {
        monitoring = {
          hosts = {
            monitoring = {
              ansible_host = aws_instance.monitoring.public_ip
              private_ip   = aws_instance.monitoring.private_ip
            }
          }
        }
        nodes = {
          hosts = { for name, instance in aws_instance.node : name => {
            ansible_host = instance.public_ip
            private_ip   = instance.private_ip
          } }
        }
      }
    }
  }
}
output "monitoring_public_ip" {
  value = aws_instance.monitoring.public_ip
}
