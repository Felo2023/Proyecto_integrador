output "cloud_run_service_url" {
  description = "Cloud Run service URL"
  value       = try(google_cloud_run_service.chatbot_api.status[0].url, "")
}

output "cloud_sql_connection_name" {
  description = "Cloud SQL connection name"
  value       = google_sql_database_instance.chatbot_db.connection_name
}

output "cloud_sql_private_ip" {
  description = "Cloud SQL private IP"
  value       = try(google_sql_database_instance.chatbot_db.private_ip_address, "")
}

output "model_bucket_name" {
  description = "GCS bucket for model artifacts"
  value       = google_storage_bucket.model_artifacts.name
}

output "model_bucket_url" {
  description = "GCS bucket URL"
  value       = "gs://${google_storage_bucket.model_artifacts.name}"
}

output "service_account_email" {
  description = "Cloud Run service account email"
  value       = google_service_account.chatbot_sa.email
}

output "db_password_secret_id" {
  description = "Secret Manager ID for DB password"
  value       = google_secret_manager_secret.db_password.secret_id
}

output "vpc_name" {
  description = "VPC network name"
  value       = google_compute_network.chatbot_vpc.name
}

output "subnet_name" {
  description = "Subnet name"
  value       = google_compute_subnetwork.chatbot_subnet.name
}
