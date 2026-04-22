"""
Conftest for pytest configuration
"""

import pytest


@pytest.fixture(scope="session")
def test_config():
    """Session-level test configuration."""
    return {
        "test_db": "test_chatbot_db",
        "test_redis": "redis://localhost:6379",
    }


@pytest.fixture
def sample_documents():
    """Sample documents for testing."""
    return [
        "Machine learning is a subset of artificial intelligence",
        "Deep learning uses neural networks with multiple layers",
        "NLP processes natural language data",
    ]


@pytest.fixture
def sample_queries():
    """Sample queries for testing."""
    return [
        "What is machine learning?",
        "How does deep learning work?",
        "What is NLP used for?",
    ]
