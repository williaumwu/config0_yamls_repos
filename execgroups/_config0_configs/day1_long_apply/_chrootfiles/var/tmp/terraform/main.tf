terraform {
  required_version = "= 1.10.5"
  required_providers {
    time = {
      source  = "hashicorp/time"
      version = "~> 0.12"
    }
  }
}

# TFConstructor supplies these even when the apply only measures elapsed time.
variable "aws_default_region" { type = string }
variable "cloud_tags" {
  type    = map(string)
  default = {}
}

resource "time_sleep" "long_apply" {
  create_duration = "960s"
}
