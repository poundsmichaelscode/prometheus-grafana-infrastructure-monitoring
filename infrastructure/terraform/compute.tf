resource "aws_instance" "monitoring" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.monitoring_instance_type
  subnet_id                   = aws_subnet.public[0].id
  associate_public_ip_address = true
  vpc_security_group_ids      = [aws_security_group.monitoring.id]
  key_name                    = aws_key_pair.admin.key_name
  iam_instance_profile        = aws_iam_instance_profile.instance.name
  metadata_options {
    http_tokens = "required"
  }
  root_block_device {
    volume_type           = "gp3"
    volume_size           = var.monitoring_volume_gib
    encrypted             = true
    delete_on_termination = true
  }
  credit_specification {
    cpu_credits = "standard"
  }
  tags = { Name = "${var.project_name}-monitoring", Role = "monitoring" }
}
resource "aws_instance" "node" {
  for_each                    = { for i, name in var.node_names : name => i }
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.node_instance_type
  subnet_id                   = aws_subnet.public[each.value % 2].id
  associate_public_ip_address = true
  vpc_security_group_ids      = [aws_security_group.nodes.id]
  key_name                    = aws_key_pair.admin.key_name
  iam_instance_profile        = aws_iam_instance_profile.instance.name
  metadata_options {
    http_tokens = "required"
  }
  root_block_device {
    volume_type           = "gp3"
    volume_size           = 10
    encrypted             = true
    delete_on_termination = true
  }
  credit_specification {
    cpu_credits = "standard"
  }
  tags = { Name = each.key, Role = "monitored" }
}
