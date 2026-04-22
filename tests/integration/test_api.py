"""
Integration tests for chat API
"""

import pytest
from fastapi.testclient import TestClient

from src.app.main import app


@pytest.fixture
def client():
    """Fixture for test client."""
    return TestClient(app)


@pytest.mark.integration
def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.integration
def test_readiness_check(client):
    """Test readiness check endpoint."""
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"


@pytest.mark.integration
def test_api_info(client):
    """Test API info endpoint."""
    response = client.get("/api/v1/info")

    assert response.status_code == 200
    assert "endpoints" in response.json()
