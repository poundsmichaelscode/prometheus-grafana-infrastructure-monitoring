resource "aws_security_group" "monitoring" {
  name_prefix = "${var.project_name}-monitoring-"
  description = "Monitoring host: SSH from trusted workstation only"
  vpc_id      = aws_vpc.main.id
}
resource "aws_security_group" "nodes" {
  name_prefix = "${var.project_name}-nodes-"
  description = "Linux nodes: private scrape and TCP probe traffic"
  vpc_id      = aws_vpc.main.id
}
resource "aws_vpc_security_group_ingress_rule" "admin" {
  for_each          = { monitoring = aws_security_group.monitoring.id, nodes = aws_security_group.nodes.id }
  security_group_id = each.value
  cidr_ipv4         = var.admin_cidr
  ip_protocol       = "tcp"
  from_port         = 22
  to_port           = 22
}
resource "aws_vpc_security_group_ingress_rule" "metrics" {
  security_group_id            = aws_security_group.nodes.id
  referenced_security_group_id = aws_security_group.monitoring.id
  ip_protocol                  = "tcp"
  from_port                    = 9100
  to_port                      = 9100
}
resource "aws_vpc_security_group_ingress_rule" "probe" {
  security_group_id            = aws_security_group.nodes.id
  referenced_security_group_id = aws_security_group.monitoring.id
  ip_protocol                  = "tcp"
  from_port                    = 22
  to_port                      = 22
}
resource "aws_vpc_security_group_egress_rule" "outbound" {
  for_each          = { monitoring = aws_security_group.monitoring.id, nodes = aws_security_group.nodes.id }
  security_group_id = each.value
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}
