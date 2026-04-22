"""
Document store management for vector databases
"""

import json
import logging
import os
from typing import Any, Dict, List, Optional

import chromadb
from chromadb.config import Settings

logger = logging.getLogger(__name__)


class DocumentStore:
    """Manage document storage and retrieval using Chroma DB."""

    def __init__(
        self, 
        db_path: str = "./chroma_db", 
        collection_name: str = "chatbot_documents"
    ):
        """
        Initialize document store.

        Args:
            db_path: Path to Chroma DB persistence directory
            collection_name: Name of the collection
        """
        self.db_path = db_path
        self.collection_name = collection_name

        # Create db directory if it doesn't exist
        os.makedirs(db_path, exist_ok=True)

        # Initialize Chroma client
        settings = Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=db_path,
            anonymized_telemetry=False,
        )
        self.client = chromadb.Client(settings)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        logger.info(f"Initialized document store at {db_path}")

    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None,
    ) -> None:
        """
        Add documents to the store.

        Args:
            documents: List of document texts
            metadatas: Optional metadata for each document
            ids: Optional custom IDs for documents
        """
        try:
            self.collection.add(
                documents=documents,
                metadatas=metadatas or [{}] * len(documents),
                ids=ids or [f"doc_{i}" for i in range(len(documents))],
            )
            logger.info(f"Added {len(documents)} documents to store")
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            raise

    def search(
        self, 
        query: str, 
        n_results: int = 5,
        where: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        """
        Search for similar documents.

        Args:
            query: Query text
            n_results: Number of results to return
            where: Optional filter conditions

        Returns:
            Search results with documents and metadata
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where,
            )
            return results
        except Exception as e:
            logger.error(f"Error searching documents: {e}")
            raise

    def update_document(
        self,
        doc_id: str,
        document: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Update an existing document.

        Args:
            doc_id: Document ID
            document: Updated document text
            metadata: Optional updated metadata
        """
        try:
            self.collection.update(
                ids=[doc_id],
                documents=[document],
                metadatas=[metadata or {}],
            )
            logger.info(f"Updated document {doc_id}")
        except Exception as e:
            logger.error(f"Error updating document: {e}")
            raise

    def delete_document(self, doc_id: str) -> None:
        """
        Delete a document.

        Args:
            doc_id: Document ID to delete
        """
        try:
            self.collection.delete(ids=[doc_id])
            logger.info(f"Deleted document {doc_id}")
        except Exception as e:
            logger.error(f"Error deleting document: {e}")
            raise

    def get_document_count(self) -> int:
        """
        Get the number of documents in the store.

        Returns:
            Number of documents
        """
        count = self.collection.count()
        return count

    def persist(self) -> None:
        """Persist the collection to disk."""
        try:
            self.client.persist()
            logger.info(f"Persisted collection to {self.db_path}")
        except Exception as e:
            logger.error(f"Error persisting collection: {e}")

    def clear_collection(self) -> None:
        """Delete all documents in the collection."""
        try:
            all_docs = self.collection.get()
            if all_docs["ids"]:
                self.collection.delete(ids=all_docs["ids"])
            logger.info("Cleared collection")
        except Exception as e:
            logger.error(f"Error clearing collection: {e}")
            raise
