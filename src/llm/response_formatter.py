"""
Response formatting and post-processing
"""

import logging
import re
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class ResponseFormatter:
    """Format and post-process LLM responses."""

    @staticmethod
    def format_with_citations(
        response_text: str,
        sources: List[Dict[str, str]],
    ) -> str:
        """
        Format response with source citations.

        Args:
            response_text: Original response text
            sources: List of source documents

        Returns:
            Formatted response with citations
        """
        formatted = response_text

        if sources:
            formatted += "\n\n**Sources:**\n"
            for i, source in enumerate(sources, 1):
                source_info = source.get("source", "Unknown")
                formatted += f"{i}. {source_info}\n"

        return formatted

    @staticmethod
    def extract_sections(text: str) -> Dict[str, str]:
        """
        Extract sections from response (Summary, Details, etc).

        Args:
            text: Response text

        Returns:
            Dictionary of sections
        """
        sections = {}

        # Split by common headers
        parts = re.split(r'\n#+\s+', text)

        for part in parts:
            lines = part.split('\n', 1)
            if len(lines) == 2:
                header = lines[0].strip()
                content = lines[1].strip()
                sections[header] = content
            else:
                sections['content'] = part.strip()

        return sections

    @staticmethod
    def clean_response(text: str) -> str:
        """
        Clean response text (remove artifacts, normalize).

        Args:
            text: Raw response text

        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = ' '.join(text.split())

        # Remove code blocks if any
        text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)

        # Remove HTML tags if any
        text = re.sub(r'<[^>]+>', '', text)

        return text.strip()

    @staticmethod
    def truncate_response(text: str, max_length: int = 1000) -> str:
        """
        Truncate response to maximum length.

        Args:
            text: Response text
            max_length: Maximum length

        Returns:
            Truncated text
        """
        if len(text) <= max_length:
            return text

        truncated = text[:max_length].rsplit(' ', 1)[0]
        return f"{truncated}..."

    @staticmethod
    def add_confidence_indicator(
        response: str,
        confidence_score: float,
    ) -> str:
        """
        Add confidence indicator to response.

        Args:
            response: Response text
            confidence_score: Confidence (0-1)

        Returns:
            Response with confidence indicator
        """
        confidence_pct = int(confidence_score * 100)
        indicator = f"\n\n*Confidence: {confidence_pct}%*"
        return response + indicator


class ChatResponseFormatter:
    """Format chat-specific responses."""

    @staticmethod
    def format_chat_response(
        content: str,
        metadata: Optional[Dict] = None,
        streaming: bool = False,
    ) -> Dict:
        """
        Format a chat response.

        Args:
            content: Response content
            metadata: Optional metadata
            streaming: Whether this is a streaming response

        Returns:
            Formatted response dict
        """
        return {
            "content": content,
            "metadata": metadata or {},
            "streaming": streaming,
            "timestamp": __import__('datetime').datetime.utcnow().isoformat(),
        }

    @staticmethod
    def format_error_response(error_message: str, error_code: str = "ERROR") -> Dict:
        """
        Format an error response.

        Args:
            error_message: Error message
            error_code: Error code

        Returns:
            Formatted error response
        """
        return {
            "error": True,
            "error_code": error_code,
            "message": error_message,
            "timestamp": __import__('datetime').datetime.utcnow().isoformat(),
        }
