variable "aws_region" {
  type    = string
  default = "us-east-1"
}
variable "project_name" {
  type    = string
  default = "observability"
}
variable "environment" {
  type    = string
  default = "lab"
}
variable "vpc_cidr" {
  type    = string
  default = "10.42.0.0/16"
}
variable "subnet_cidrs" {
  type    = list(string)
  default = ["10.42.1.0/24", "10.42.2.0/24"]
  validation {
    condition     = length(var.subnet_cidrs) == 2
    error_message = "Provide exactly two non-overlapping subnet CIDRs."
  }
}
variable "admin_cidr" {
  description = "Trusted workstation IPv4 /32; never use 0.0.0.0/0."
  type        = string
  validation {
    condition     = can(cidrnetmask(var.admin_cidr)) && endswith(var.admin_cidr, "/32")
    error_message = "Use a single trusted IPv4 address with /32."
  }
}
variable "ssh_public_key" {
  description = "OpenSSH public key only. Never supply a private key."
  type        = string
}
variable "monitoring_instance_type" {
  type    = string
  default = "t3.small"
}
variable "node_instance_type" {
  type    = string
  default = "t3.micro"
}
variable "node_names" {
  type    = list(string)
  default = ["app-01", "app-02"]
  validation {
    condition     = length(var.node_names) >= 2 && length(distinct(var.node_names)) == length(var.node_names) && alltrue([for name in var.node_names : can(regex("^[a-z][a-z0-9-]*$", name))])
    error_message = "Provide at least two unique lowercase host names."
  }
}
variable "monitoring_volume_gib" {
  type    = number
  default = 20
}
