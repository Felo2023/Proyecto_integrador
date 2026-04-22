variable "gcp_project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "gcp_region" {
  description = "GCP Region"
  type        = string
  default     = "us-central1"
}

variable "environment" {
  description = "Environment (development, staging, production)"
  type        = string
  default     = "development"

  validation {
    condition     = contains(["development", "staging", "production"], var.environment)
    error_message = "Environment must be development, staging, or production."
  }
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "chatbot-mlops"
}

variable "subnet_cidr" {
  description = "CIDR range for subnet"
  type        = string
  default     = "10.0.0.0/24"
}

variable "sql_instance_type" {
  description = "Cloud SQL instance tier"
  type        = string
  default     = "db-f1-micro"
}

variable "db_user" {
  description = "Database user"
  type        = string
  default     = "chatbot_user"
}

variable "container_image" {
  description = "Container image URI for Cloud Run"
  type        = string
  default     = ""
}

variable "redis_tier" {
  description = "Redis tier"
  type        = string
  default     = "basic"
}

variable "redis_size_gb" {
  description = "Redis instance size in GB"
  type        = number
  default     = 1
}
