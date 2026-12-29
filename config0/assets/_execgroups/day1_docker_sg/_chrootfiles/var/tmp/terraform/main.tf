terraform {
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

resource "aws_security_group" "docker" {
  name    = "day1-docker"
  vpc_id  = var.vpc_id
  ingress = []

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(var.cloud_tags, { Name = "day1-docker" })
}

output "sg_id" { value = aws_security_group.docker.id }
