variable "aws_region" {
  description = "AWS region where the EC2 instance will be created."
  type        = string
  default     = "us-east-1"
}

variable "instance_type" {
  description = "EC2 instance size used for Jenkins and K3s."
  type        = string
  default     = "t3.medium"
}

variable "key_name" {
  description = "Logical name for the EC2 SSH key pair."
  type        = string
  default     = "house-price-devops-key"
}

variable "public_key" {
  description = "Your SSH public key for EC2 access."
  type        = string
}

variable "allowed_cidr" {
  description = "CIDR block allowed to reach SSH, Jenkins, FastAPI, and K3s API."
  type        = string
  default     = "0.0.0.0/0"
}

variable "instance_name" {
  description = "Name tag for the EC2 instance."
  type        = string
  default     = "house-price-devops-ec2"
}

