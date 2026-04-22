"""
Data pipeline for document ingestion and preprocessing
"""

import json
import logging
import os
from typing import Any, Dict, List, Optional

from src.rag.document_store import DocumentStore
from src.rag.embeddings import EmbeddingGenerator

logger = logging.getLogger(__name__)


class DataPipeline:
    """Pipeline for data ingestion, preprocessing, and embedding generation."""

    def __init__(
        self,
        document_store: DocumentStore,
        embedding_generator: EmbeddingGenerator,
        chunk_size: int = 512,
        chunk_overlap: int = 50,
    ):
        """
        Initialize data pipeline.

        Args:
            document_store: Document store instance
            embedding_generator: Embedding generator instance
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
        """
        self.document_store = document_store
        self.embedding_generator = embedding_generator
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        logger.info(
            f"Initialized data pipeline with chunk_size={chunk_size}, "
            f"overlap={chunk_overlap}"
        )

    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks.

        Args:
            text: Text to chunk

        Returns:
            List of text chunks
        """
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - self.chunk_overlap
        
        return chunks

    def load_json_documents(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Load documents from JSON file.

        Args:
            file_path: Path to JSON file

        Returns:
            List of documents
        """
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                documents = json.load(f)
            logger.info(f"Loaded {len(documents)} documents from {file_path}")
            return documents
        except Exception as e:
            logger.error(f"Error loading JSON documents: {e}")
            raise

    def load_text_files(self, directory: str) -> List[Dict[str, Any]]:
        """
        Load all text files from a directory.

        Args:
            directory: Path to directory containing text files

        Returns:
            List of documents with metadata
        """
        documents = []
        
        try:
            for filename in os.listdir(directory):
                if filename.endswith((".txt", ".md")):
                    file_path = os.path.join(directory, filename)
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    
                    documents.append({
                        "filename": filename,
                        "content": content,
                        "source": file_path,
                    })
            
            logger.info(f"Loaded {len(documents)} text files from {directory}")
            return documents
        except Exception as e:
            logger.error(f"Error loading text files: {e}")
            raise

    def preprocess_documents(
        self, 
        documents: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Preprocess documents (cleaning, chunking).

        Args:
            documents: List of raw documents

        Returns:
            List of preprocessed documents
        """
        processed = []
        
        for doc in documents:
            content = doc.get("content", "")
            
            # Clean text
            content = content.strip()
            content = " ".join(content.split())  # Normalize whitespace
            
            # Skip empty documents
            if not content:
                continue
            
            # Chunk if too long
            chunks = self.chunk_text(content)
            
            for i, chunk in enumerate(chunks):
                processed.append({
                    "content": chunk,
                    "source": doc.get("source", "unknown"),
                    "filename": doc.get("filename", "unknown"),
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                })
        
        logger.info(f"Preprocessed {len(processed)} chunks from {len(documents)} documents")
        return processed

    def ingest_pipeline(
        self,
        source_file: str,
        source_type: str = "json",
    ) -> Dict[str, Any]:
        """
        Complete ingestion pipeline: load -> preprocess -> embed -> store.

        Args:
            source_file: Path to source file
            source_type: Type of source ("json" or "directory")

        Returns:
            Pipeline execution results
        """
        try:
            # Load documents
            if source_type == "json":
                documents = self.load_json_documents(source_file)
            elif source_type == "directory":
                documents = self.load_text_files(source_file)
            else:
                raise ValueError(f"Unknown source type: {source_type}")
            
            # Preprocess
            processed_docs = self.preprocess_documents(documents)
            
            # Extract texts and metadata
            texts = [doc["content"] for doc in processed_docs]
            metadatas = [
                {
                    "source": doc["source"],
                    "filename": doc["filename"],
                    "chunk_index": doc["chunk_index"],
                }
                for doc in processed_docs
            ]
            
            # Store in document store
            ids = [f"doc_{i}" for i in range(len(texts))]
            self.document_store.add_documents(
                documents=texts,
                metadatas=metadatas,
                ids=ids,
            )
            
            logger.info(
                f"Successfully ingested {len(texts)} documents from {source_file}"
            )
            return {
                "status": "success",
                "source": source_file,
                "documents_processed": len(documents),
                "chunks_created": len(processed_docs),
                "stored_in_vector_db": len(texts),
            }
        except Exception as e:
            logger.error(f"Error in ingestion pipeline: {e}")
            raise
