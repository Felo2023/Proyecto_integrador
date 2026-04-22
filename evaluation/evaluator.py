"""
Custom evaluation metrics for chatbot responses
"""

import logging
from typing import Dict, List, Optional

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


class EvaluationMetrics:
    """Calculate evaluation metrics for chatbot responses."""

    @staticmethod
    def exact_match(prediction: str, reference: str) -> bool:
        """
        Check exact match between prediction and reference.

        Args:
            prediction: Generated response
            reference: Reference response

        Returns:
            True if exact match
        """
        return prediction.strip().lower() == reference.strip().lower()

    @staticmethod
    def token_overlap(prediction: str, reference: str) -> float:
        """
        Calculate token overlap (Jaccard similarity).

        Args:
            prediction: Generated response
            reference: Reference response

        Returns:
            Overlap score (0-1)
        """
        pred_tokens = set(prediction.lower().split())
        ref_tokens = set(reference.lower().split())

        intersection = len(pred_tokens & ref_tokens)
        union = len(pred_tokens | ref_tokens)

        return intersection / union if union > 0 else 0

    @staticmethod
    def semantic_similarity(
        pred_embedding: List[float],
        ref_embedding: List[float],
    ) -> float:
        """
        Calculate semantic similarity using cosine similarity.

        Args:
            pred_embedding: Prediction embedding
            ref_embedding: Reference embedding

        Returns:
            Similarity score (0-1)
        """
        sim = cosine_similarity(
            [pred_embedding],
            [ref_embedding]
        )[0][0]
        return float(sim)

    @staticmethod
    def response_length_ratio(prediction: str, reference: str) -> float:
        """
        Calculate length ratio of prediction to reference.

        Args:
            prediction: Generated response
            reference: Reference response

        Returns:
            Length ratio
        """
        pred_len = len(prediction)
        ref_len = len(reference)
        return pred_len / ref_len if ref_len > 0 else 0

    @staticmethod
    def hallucination_check(
        response: str,
        context: str,
        threshold: float = 0.5,
    ) -> bool:
        """
        Simple hallucination check based on token coverage.

        Args:
            response: Generated response
            context: Source context
            threshold: Minimum coverage threshold

        Returns:
            True if likely hallucination (low coverage)
        """
        response_tokens = set(response.lower().split())
        context_tokens = set(context.lower().split())

        coverage = len(response_tokens & context_tokens) / len(response_tokens)
        return coverage < threshold


class BatchEvaluator:
    """Evaluate batch of chatbot responses."""

    def __init__(self, metrics: EvaluationMetrics):
        """Initialize batch evaluator."""
        self.metrics = metrics

    def evaluate_batch(
        self,
        predictions: List[str],
        references: List[str],
    ) -> Dict[str, float]:
        """
        Evaluate batch of predictions.

        Args:
            predictions: List of generated responses
            references: List of reference responses

        Returns:
            Dictionary of aggregated metrics
        """
        results = {
            "exact_match_count": 0,
            "avg_token_overlap": 0,
            "avg_length_ratio": 0,
            "hallucination_count": 0,
        }

        for pred, ref in zip(predictions, references):
            if self.metrics.exact_match(pred, ref):
                results["exact_match_count"] += 1

            results["avg_token_overlap"] += self.metrics.token_overlap(pred, ref)
            results["avg_length_ratio"] += self.metrics.response_length_ratio(pred, ref)

        n = len(predictions)
        results["exact_match_rate"] = results["exact_match_count"] / n
        results["avg_token_overlap"] /= n
        results["avg_length_ratio"] /= n

        return results
