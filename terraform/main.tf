terraform {
  required_version = ">= 1.5"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }

  # Uncomment after first apply to store state in GCS
  # backend "gcs" {
  #   bucket = "your-project-terraform-state"
  #   prefix = "chatbot-mlops"
  # }
}

provider "google" {
  project = var.gcp_project_id
  region  = var.gcp_region

  default_labels {
    environment = var.environment
    application = "chatbot-mlops"
    terraform   = "true"
  }
}

provider "google-beta" {
  project = var.gcp_project_id
  region  = var.gcp_region
}

# Enable required APIs
resource "google_project_service" "required_apis" {
  for_each = toset([
    "aiplatform.googleapis.com",
    "run.googleapis.com",
    "sql-component.googleapis.com",
    "compute.googleapis.com",
    "cloudkms.googleapis.com",
    "secretmanager.googleapis.com",
    "cloudbuild.googleapis.com",
    "artifactregistry.googleapis.com",
    "logging.googleapis.com",
    "monitoring.googleapis.com",
  ])

  service            = each.value
  disable_on_destroy = false
}

# VPC Network
resource "google_compute_network" "chatbot_vpc" {
  name                    = "${var.project_name}-vpc"
  auto_create_subnetworks = false
}

# Subnet
resource "google_compute_subnetwork" "chatbot_subnet" {
  name          = "${var.project_name}-subnet"
  ip_cidr_range = var.subnet_cidr
  region        = var.gcp_region
  network       = google_compute_network.chatbot_vpc.id

  private_ip_google_access = true

  log_config {
    aggregation_interval = "INTERVAL_5_SEC"
    flow_logs_enabled    = true
  }
}

# Cloud Run Service Account
resource "google_service_account" "chatbot_sa" {
  account_id   = "${var.project_name}-sa"
  display_name = "ChatBot MLOps Service Account"
}

# Grant necessary permissions
resource "google_project_iam_member" "chatbot_permissions" {
  for_each = toset([
    "roles/aiplatform.user",
    "roles/cloudsql.client",
    "roles/storage.objectViewer",
    "roles/secretmanager.secretAccessor",
    "roles/cloudlogging.logWriter",
    "roles/cloudtrace.agent",
  ])

  project = var.gcp_project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.chatbot_sa.email}"
}

# Cloud SQL Instance
resource "google_sql_database_instance" "chatbot_db" {
  name             = "${var.project_name}-db-${var.environment}"
  database_version = "POSTGRES_15"
  region           = var.gcp_region

  settings {
    tier              = var.sql_instance_type
    availability_type = var.environment == "production" ? "REGIONAL" : "ZONAL"

    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = var.environment == "production"
      backup_retention_settings {
        retained_backups = 30
        retention_unit   = "COUNT"
      }
    }

    database_flags {
      name  = "max_connections"
      value = "100"
    }

    database_flags {
      name  = "log_connections"
      value = "on"
    }

    ip_configuration {
      require_ssl = false
      # For production, use private IP with Cloud SQL Proxy
    }
  }

  deletion_protection = var.environment == "production"
}

# Database
resource "google_sql_database" "chatbot_database" {
  name     = "chatbot_db"
  instance = google_sql_database_instance.chatbot_db.name
}

# Database User
resource "google_sql_user" "chatbot_user" {
  name     = var.db_user
  instance = google_sql_database_instance.chatbot_db.name
  password = random_password.db_password.result
}

# Random password for DB
resource "random_password" "db_password" {
  length  = 32
  special = true
}

# Store DB password in Secret Manager
resource "google_secret_manager_secret" "db_password" {
  secret_id = "${var.project_name}-db-password"
  replication {
    automatic = true
  }
}

resource "google_secret_manager_secret_version" "db_password" {
  secret      = google_secret_manager_secret.db_password.id
  secret_data = random_password.db_password.result
}

# Cloud Storage Bucket for model artifacts
resource "google_storage_bucket" "model_artifacts" {
  name          = "${var.gcp_project_id}-${var.project_name}-models"
  location      = var.gcp_region
  force_destroy = false

  versioning {
    enabled = true
  }

  uniform_bucket_level_access = true

  labels = {
    environment = var.environment
  }
}

# Cloud Run Service
resource "google_cloud_run_service" "chatbot_api" {
  name     = "${var.project_name}-api"
  location = var.gcp_region

  template {
    spec {
      service_account_name = google_service_account.chatbot_sa.email

      containers {
        image = var.container_image != "" ? var.container_image : "gcr.io/cloud-builders/gke-deploy:stable"

        ports {
          container_port = 8000
        }

        env {
          name  = "ENVIRONMENT"
          value = var.environment
        }

        env {
          name  = "LOG_LEVEL"
          value = "INFO"
        }

        env {
          name  = "GCP_PROJECT_ID"
          value = var.gcp_project_id
        }

        resources {
          limits = {
            cpu    = "2"
            memory = "1Gi"
          }
        }
      }

      timeout_seconds = 300
    }

    metadata {
      annotations = {
        "autoscaling.knative.dev/maxScale" = "100"
        "autoscaling.knative.dev/minScale" = "1"
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }

  depends_on = [
    google_project_service.required_apis["run.googleapis.com"]
  ]
}

# Allow unauthenticated access (configure as needed)
resource "google_cloud_run_service_iam_member" "public_access" {
  service  = google_cloud_run_service.chatbot_api.name
  location = google_cloud_run_service.chatbot_api.location
  role     = "roles/run.invoker"
  member   = "allUsers"
}

# Cloud Logging
resource "google_logging_project_sink" "chatbot_logs" {
  name        = "${var.project_name}-logs"
  destination = "logging.googleapis.com/projects/${var.gcp_project_id}/logs/chatbot"

  filter = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"${google_cloud_run_service.chatbot_api.name}\""
}

# Monitoring Alert Policy (High Error Rate)
resource "google_monitoring_alert_policy" "chatbot_error_rate" {
  display_name = "${var.project_name} - High Error Rate"

  conditions {
    display_name = "Error rate > 5%"

    condition_threshold {
      filter          = "resource.type = \"cloud_run_revision\" AND resource.labels.service_name = \"${google_cloud_run_service.chatbot_api.name}\" AND metric.type = \"run.googleapis.com/request_count\" AND metric.response_code_class = \"5xx\""
      duration        = "60s"
      comparison      = "COMPARISON_GT"
      threshold_value = 0.05

      aggregations {
        alignment_period  = "60s"
        per_series_aligner = "ALIGN_RATE"
      }
    }
  }

  notification_channels = []  # Add your notification channels

  enabled = true
}

# Outputs
output "cloud_run_url" {
  value       = google_cloud_run_service.chatbot_api.status[0].url
  description = "URL of the Cloud Run service"
}

output "database_instance_name" {
  value       = google_sql_database_instance.chatbot_db.name
  description = "Cloud SQL instance name"
}

output "model_bucket_name" {
  value       = google_storage_bucket.model_artifacts.name
  description = "GCS bucket for model artifacts"
}

output "service_account_email" {
  value       = google_service_account.chatbot_sa.email
  description = "Service account email"
}
