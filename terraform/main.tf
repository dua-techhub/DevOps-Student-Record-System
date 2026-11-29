terraform {
  required_version = ">= 1.5"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.0" }
  }
}
provider "aws" { region = var.region }
module "network" {
  source = "./modules/network"
  admin_cidr = var.admin_cidr
}
data "aws_ssm_parameter" "ubuntu" {
  name = "/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}
resource "aws_key_pair" "admin" {
  key_name = "student-record-assignment2"
  public_key = file(pathexpand(var.public_key_path))
}
resource "aws_instance" "k3s" {
  ami = data.aws_ssm_parameter.ubuntu.value
  instance_type = var.instance_type
  subnet_id = module.network.subnet_id
  vpc_security_group_ids = [module.network.security_group_id]
  associate_public_ip_address = true
  key_name = aws_key_pair.admin.key_name
  metadata_options {
    http_tokens = "required"
  }
  root_block_device {
    volume_type = "gp3"
    volume_size = 30
    encrypted = true
    delete_on_termination = true
  }
  tags = { Name = "student-record-k3s" }
}
output "public_ip" { value = aws_instance.k3s.public_ip }
