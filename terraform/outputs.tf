output "ec2_public_ip" {
  description = "Public IP address of the EC2 instance."
  value       = aws_instance.this.public_ip
}

output "ec2_public_dns" {
  description = "Public DNS name of the EC2 instance."
  value       = aws_instance.this.public_dns
}

output "ssh_command" {
  description = "Example SSH command for the created instance."
  value       = "ssh ubuntu@${aws_instance.this.public_ip}"
}

