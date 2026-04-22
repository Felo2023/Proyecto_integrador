"""
RAG Retriever for document retrieval and ranking
"""

import logging
from typing import Any, Dict, List, Optional

from src.rag.document_store import DocumentStore
from src.rag.embeddings import EmbeddingGenerator

logger = logging.getLogger(__name__)


class RAGRetriever:
    """Retrieve relevant documents for a query using RAG."""

    def __init__(
        self,
        document_store: DocumentStore,
        embedding_generator: EmbeddingGenerator,
        top_k: int = 5,
    ):
        """
        Initialize RAG retriever.

        Args:
            document_store: Document store instance
            embedding_generator: Embedding generator instance
            top_k: Number of top results to return
        """
        self.document_store = document_store
        self.embedding_generator = embedding_generator
        self.top_k = top_k
        logger.info(f"Initialized RAG retriever with top_k={top_k}")

    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Retrieve relevant documents for a query.

        Args:
            query: Query text
            top_k: Override default top_k
            filters: Optional metadata filters

        Returns:
            Retrieved documents with scores and metadata
        """
        try:
            k = top_k or self.top_k
            
            # Search in document store
            results = self.document_store.search(
                query=query,
                n_results=k,
                where=filters,
            )
            
            # Format results
            retrieved_docs = []
            for i, doc in enumerate(results["documents"][0]):
                retrieved_docs.append({
                    "rank": i + 1,
                    "content": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if "distances" in results else None,
                    "id": results["ids"][0][i] if results["ids"] else None,
                })
            
            logger.info(f"Retrieved {len(retrieved_docs)} documents for query")
            return {
                "query": query,
                "documents": retrieved_docs,
                "total_retrieved": len(retrieved_docs),
            }
        except Exception as e:
            logger.error(f"Error retrieving documents: {e}")
            raise

    def retrieve_with_threshold(
        self,
        query: str,
        threshold: float = 0.5,
    ) -> Dict[str, Any]:
        """
        Retrieve documents with a similarity threshold.

        Args:
            query: Query text
            threshold: Minimum similarity score (0-1)

        Returns:
            Retrieved documents above threshold
        """
        try:
            # Get more results initially, then filter by threshold
            results = self.document_store.search(
                query=query,
                n_results=self.top_k * 3,  # Get more to filter
            )
            
            # Filter by threshold
            filtered_docs = []
            for i, doc in enumerate(results["documents"][0]):
                distance = results["distances"][0][i] if "distances" in results else 1.0
                similarity = 1 - distance  # Convert distance to similarity
                
                if similarity >= threshold:
                    filtered_docs.append({
                        "rank": len(filtered_docs) + 1,
                        "content": doc,
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                        "similarity_score": similarity,
                        "id": results["ids"][0][i] if results["ids"] else None,
                    })
            
            logger.info(
                f"Retrieved {len(filtered_docs)} documents above "
                f"threshold {threshold}"
            )
            return {
                "query": query,
                "threshold": threshold,
                "documents": filtered_docs,
                "total_retrieved": len(filtered_docs),
            }
        except Exception as e:
            logger.error(f"Error retrieving with threshold: {e}")
            raise

    def batch_retrieve(
        self,
        queries: List[str],
        top_k: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve documents for multiple queries.

        Args:
            queries: List of query texts
            top_k: Override default top_k

        Returns:
            List of retrieval results
        """
        results = []
        for query in queries:
            result = self.retrieve(query, top_k=top_k)
            results.append(result)
        return results
