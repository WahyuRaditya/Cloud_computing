#!/bin/bash
set -euxo pipefail

# Install Docker di Amazon Linux 2023
dnf update -y
dnf install -y docker
systemctl enable --now docker

# Login ke Amazon ECR (sesuaikan REGION & ACCOUNT_ID)
AWS_REGION="ap-southeast-1"
ECR_REGISTRY="<AWS_ACCOUNT_ID>.dkr.ecr.${AWS_REGION}.amazonaws.com"
aws ecr get-login-password --region "${AWS_REGION}" | docker login --username AWS --password-stdin "${ECR_REGISTRY}"

# Pull dan jalankan container backend (kredensial S3 otomatis via IAM Role EC2)
docker pull "${ECR_REGISTRY}/hotel-backend:latest"
docker run -d --name hotel-backend --restart always -p 80:5000 \
  -e DB_HOST="<RDS_ENDPOINT>" \
  -e DB_PORT="5432" \
  -e DB_USER="hotel_admin" \
  -e DB_PASSWORD="<DB_PASSWORD_DARI_SECRETS_MANAGER>" \
  -e DB_NAME="hotel_db" \
  -e S3_BUCKET_NAME="<NAMA_BUCKET_S3>" \
  -e AWS_REGION="${AWS_REGION}" \
  "${ECR_REGISTRY}/hotel-backend:latest"
