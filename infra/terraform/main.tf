terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_bigquery_dataset" "ml_features" {
  dataset_id = "ml_features"
  location   = "US"
}

resource "google_service_account" "feature_publisher" {
  account_id   = "feature-publisher"
  display_name = "Online feature publisher"
}

resource "google_service_account" "model_trainer" {
  account_id   = "model-trainer"
  display_name = "Vertex AI model trainer"
}
