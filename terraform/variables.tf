variable "region" {
  type = string
  default = "us-east-1"
}
variable "instance_type" {
  type = string
  default = "t3.large"
}
variable "admin_cidr" {
  type = string
  validation {
    condition = can(cidrhost(var.admin_cidr, 0)) && endswith(var.admin_cidr, "/32")
    error_message = "Use your own public IPv4 address with /32."
  }
}
variable "public_key_path" {
  type = string
  default = "~/.ssh/id_ed25519.pub"
}
