"""
GCP utilities and helpers
"""

import logging
from typing import Optional

from google.auth import default
from google.cloud import aiplatform
from google.cloud import logging as cloud_logging

logger = logging.getLogger(__name__)


def get_gcp_credentials():
    """Get GCP credentials from environment."""
    try:
        credentials, project_id = default()
        logger.info(f"Loaded GCP credentials for project: {project_id}")
        return credentials, project_id
    except Exception as e:
        logger.error(f"Error loading GCP credentials: {e}")
        raise


def initialize_vertex_ai(project_id: str, location: str = "us-central1") -> None:
    """
    Initialize Vertex AI SDK.

    Args:
        project_id: GCP project ID
        location: GCP region
    """
    try:
        aiplatform.init(project=project_id, location=location)
        logger.info(f"Initialized Vertex AI for project {project_id} in {location}")
    except Exception as e:
        logger.error(f"Error initializing Vertex AI: {e}")
        raise


def setup_cloud_logging(project_id: str) -> None:
    """
    Setup Google Cloud Logging.

    Args:
        project_id: GCP project ID
    """
    try:
        client = cloud_logging.Client(project=project_id)
        client.setup_logging()
        logger.info(f"Configured Cloud Logging for project {project_id}")
    except Exception as e:
        logger.error(f"Error setting up Cloud Logging: {e}")


def get_secret(secret_id: str, project_id: str, version_id: str = "latest") -> str:
    """
    Retrieve a secret from Google Secret Manager.

    Args:
        secret_id: ID of the secret
        project_id: GCP project ID
        version_id: Version of the secret

    Returns:
        Secret value
    """
    try:
        from google.cloud import secretmanager

        client = secretmanager.SecretManagerServiceClient()
        name = f"projects/{project_id}/secrets/{secret_id}/versions/{version_id}"
        response = client.access_secret_version(request={"name": name})
        secret_value = response.payload.data.decode("UTF-8")
        logger.debug(f"Retrieved secret {secret_id}")
        return secret_value
    except Exception as e:
        logger.error(f"Error retrieving secret {secret_id}: {e}")
        raise
