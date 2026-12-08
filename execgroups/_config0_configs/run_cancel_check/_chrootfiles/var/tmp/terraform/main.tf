# User story 20, Cancel of a run: one SSM parameter behind a 5 minute sleep.
# The parameter is created last, so it exists only when the apply was not cut
# off. A standard String parameter costs nothing.
terraform {
  required_version = ">= 1.1.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    time = {
      source  = "hashicorp/time"
      version = "~> 0.12"
    }
  }
}

provider "aws" {
  region = var.aws_default_region

  default_tags {
    tags = merge(var.cloud_tags, { orchestrated_by = "config0" })
  }
}

resource "time_sleep" "before_parameter" {
  create_duration = "300s"
}

resource "aws_ssm_parameter" "check" {
  name  = var.parameter_name
  type  = "String"
  value = "the apply ran to its end"

  depends_on = [time_sleep.before_parameter]
}
