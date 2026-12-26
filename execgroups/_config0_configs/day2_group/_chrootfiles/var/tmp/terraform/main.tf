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
variable "vpc_id" { type = string }
variable "cloud_tags" {
  type    = map(string)
  default = {}
}

provider "aws" {
  region = var.aws_default_region
}

resource "aws_security_group" "replay" {
  name    = "day2-host"
  vpc_id  = var.vpc_id
  ingress = []

  egress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(var.cloud_tags, { Name = "day2-host" })
}

output "sg_id" { value = aws_security_group.replay.id }
