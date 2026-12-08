variable "aws_default_region" {
  type    = string
  default = "ap-northeast-1"
}

variable "parameter_name" {
  type = string
}

variable "cloud_tags" {
  type    = map(string)
  default = {}
}
