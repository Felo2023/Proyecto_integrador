"""
Unit tests for RAG components
"""

import pytest

from src.rag.embeddings import EmbeddingGenerator
from src.rag.document_store import DocumentStore


@pytest.fixture
def embedding_generator():
    """Fixture for embedding generator."""
    return EmbeddingGenerator()


@pytest.fixture
def document_store(tmp_path):
    """Fixture for document store."""
    return DocumentStore(db_path=str(tmp_path / "test_db"))


@pytest.mark.unit
def test_embedding_generation(embedding_generator):
    """Test embedding generation."""
    texts = ["Hello world", "How are you?"]
    embeddings = embedding_generator.embed_documents(texts)

    assert len(embeddings) == 2
    assert len(embeddings[0]) > 0
    assert isinstance(embeddings[0][0], float)


@pytest.mark.unit
def test_embedding_query(embedding_generator):
    """Test query embedding."""
    query = "What is AI?"
    embedding = embedding_generator.embed_query(query)

    assert len(embedding) > 0
    assert isinstance(embedding[0], float)


@pytest.mark.unit
def test_document_store_add(document_store):
    """Test adding documents to store."""
    documents = ["Document 1", "Document 2"]
    document_store.add_documents(documents)

    assert document_store.get_document_count() == 2


@pytest.mark.unit
def test_document_store_search(document_store):
    """Test searching documents."""
    documents = ["AI is amazing", "Machine learning is powerful"]
    document_store.add_documents(documents)

    results = document_store.search("AI", n_results=1)

    assert len(results["documents"]) > 0
