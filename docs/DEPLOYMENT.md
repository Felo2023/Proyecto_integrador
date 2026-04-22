# Deployment Guide

## Prerequisites

- GCP Account with billing enabled
- gcloud CLI installed and configured
- Terraform >= 1.5
- Docker and Docker Compose
- Python 3.10+

## Step 1: Setup GCP Project

```bash
# Set project ID
export PROJECT_ID="your-gcp-project-id"
gcloud config set project $PROJECT_ID

# Enable required APIs
gcloud services enable \
  aiplatform.googleapis.com \
  run.googleapis.com \
  sql-component.googleapis.com \
  compute.googleapis.com \
  cloudkms.googleapis.com \
  secretmanager.googleapis.com

# Create service account
gcloud iam service-accounts create chatbot-mlops-sa \
  --display-name="ChatBot MLOps Service Account"

# Grant permissions
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:chatbot-mlops-sa@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/editor"
```

## Step 2: Configure Environment

```bash
# Copy example configuration
cp .env.example .env
cp terraform/terraform.tfvars.example terraform/terraform.tfvars

# Edit with your values
nano .env
nano terraform/terraform.tfvars
```

## Step 3: Local Development

```bash
# Setup local environment
./scripts/setup.sh

# Start services
docker-compose up -d

# Run tests
./scripts/test.sh

# Start application
python -m src.app.main
```

## Step 4: Build Container

```bash
# Build Docker image
docker build -t chatbot-api:latest -f Dockerfile --target production .

# Test locally
docker run -p 8000:8000 chatbot-api:latest
```

## Step 5: Deploy to GCP

```bash
# Authenticate
gcloud auth application-default login

# Deploy to Cloud Run (using Terraform)
./scripts/deploy.sh production
```

## Step 6: Post-Deployment

```bash
# Get service URL
gcloud run services describe chatbot-mlops-api \
  --region us-central1 \
  --format 'value(status.url)'

# Test endpoint
curl https://<SERVICE_URL>/health

# View logs
gcloud run logs read chatbot-mlops-api --region us-central1
```

## Monitoring

```bash
# View Cloud Logs
gcloud logging read "resource.type=cloud_run_revision" --limit 50

# View metrics
gcloud monitoring metrics-descriptors list

# Set up dashboard
gcloud monitoring dashboards create --config-from-file=config/dashboard.json
```

## Troubleshooting

### Issue: "Service account not found"
```bash
# Re-create service account and grant permissions
gcloud iam service-accounts create chatbot-mlops-sa
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:chatbot-mlops-sa@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/editor"
```

### Issue: "Cloud SQL connection failed"
```bash
# Check Cloud SQL instance
gcloud sql instances describe chatbot-mlops-db

# Get connection name
gcloud sql instances describe chatbot-mlops-db \
  --format='get(connectionName)'
```

### Issue: "Permission denied" on Cloud Run
```bash
# Re-grant permissions to service account
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:chatbot-mlops-sa@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/run.invoker"
```

## Rollback

```bash
# Rollback to previous version
gcloud run deploy chatbot-mlops-api \
  --image <PREVIOUS_IMAGE> \
  --region us-central1

# Or using Terraform
cd terraform
terraform destroy
terraform apply
```

## Cost Monitoring

```bash
# View project costs
gcloud billing accounts list
gcloud compute project-info describe --project=$PROJECT_ID

# Set up budget alert
gcloud billing budgets create --billing-account=BILLING_ACCOUNT_ID \
  --display-name="ChatBot MLOps Budget" \
  --budget-amount=100
```
