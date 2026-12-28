terraform {
  required_version = "= 1.10.5"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

variable "aws_default_region" { type = string }
variable "hostname" { type = string }
variable "instance_type" { type = string }
variable "subnet_id" { type = string }
variable "sg_id" { type = string }
variable "instance_profile_name" { type = string }
variable "managed_tag_key" { type = string }
variable "managed_tag_value" { type = string }
variable "run_marker" { type = string }
variable "associate_public_ip_address" { type = bool }
variable "cloud_tags" {
  type    = map(string)
  default = {}
}

variable "day1_secret" {
  type      = string
  sensitive = true
  # Folder destroy can run without the original workflow's environment.
  default = null
}

provider "aws" {
  region = var.aws_default_region
}

data "aws_caller_identity" "current" {}

data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }
}

resource "aws_instance" "server" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_type
  subnet_id                   = var.subnet_id
  vpc_security_group_ids      = [var.sg_id]
  associate_public_ip_address = var.associate_public_ip_address
  iam_instance_profile        = var.instance_profile_name
  tags = merge(var.cloud_tags, {
    Name                  = var.hostname
    orchestrated_by       = "config0"
    (var.managed_tag_key) = var.managed_tag_value
    run_marker            = var.run_marker
    secret_sha256         = nonsensitive(var.day1_secret == null ? null : sha256(var.day1_secret))
  })
  lifecycle {
    precondition {
      condition     = var.day1_secret != null && var.day1_secret != ""
      error_message = "The day-one server needs the test secret."
    }
  }
}

output "account_id" { value = data.aws_caller_identity.current.account_id }
output "region" { value = var.aws_default_region }
output "instance_id" { value = aws_instance.server.id }
output "instance_profile" { value = aws_instance.server.iam_instance_profile }
output "managed_tag_key" { value = var.managed_tag_key }
output "managed_tag_value" { value = var.managed_tag_value }
output "private_ip" { value = aws_instance.server.private_ip }
output "public_ip" { value = aws_instance.server.public_ip }
