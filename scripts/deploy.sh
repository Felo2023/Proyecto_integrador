#!/bin/bash

# Deploy script for ChatBot MLOps
# Usage: ./scripts/deploy.sh <environment>

set -e

ENVIRONMENT=${1:-development}
REGION="us-central1"

echo "=========================================="
echo "Deploying ChatBot MLOps to $ENVIRONMENT"
echo "=========================================="

# Validate environment
if [[ ! "$ENVIRONMENT" =~ ^(development|staging|production)$ ]]; then
    echo "Error: Invalid environment. Use 'development', 'staging', or 'production'"
    exit 1
fi

# Load environment variables
if [ -f ".env.$ENVIRONMENT" ]; then
    source ".env.$ENVIRONMENT"
    echo "✓ Loaded environment variables from .env.$ENVIRONMENT"
else
    echo "Error: .env.$ENVIRONMENT not found"
    exit 1
fi

# Initialize Terraform
echo "Initializing Terraform..."
cd terraform
terraform init -upgrade

# Plan deployment
echo "Planning Terraform deployment..."
terraform plan \
    -var="gcp_project_id=$GCP_PROJECT_ID" \
    -var="gcp_region=$REGION" \
    -var="environment=$ENVIRONMENT" \
    -out=tfplan

# Apply deployment
echo "Applying Terraform deployment..."
terraform apply tfplan

# Get outputs
echo "Retrieving deployment outputs..."
SERVICE_URL=$(terraform output -raw cloud_run_service_url)
DB_CONNECTION=$(terraform output -raw cloud_sql_connection_name)

echo ""
echo "=========================================="
echo "✓ Deployment successful!"
echo "=========================================="
echo "Service URL: $SERVICE_URL"
echo "Database: $DB_CONNECTION"
echo "Environment: $ENVIRONMENT"
echo ""
echo "Next steps:"
echo "1. Test the API: curl $SERVICE_URL/health"
echo "2. View logs: gcloud run logs read $SERVICE_NAME --region $REGION"
echo ""

cd ..
