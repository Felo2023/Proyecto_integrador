"""
Vertex AI Gemini API client
"""

import logging
from typing import Optional

import google.generativeai as genai

logger = logging.getLogger(__name__)


class GeminiClient:
    """Client for Google Gemini API via Vertex AI."""

    def __init__(
        self,
        api_key: str,
        model_name: str = "gemini-1.5-pro",
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ):
        """
        Initialize Gemini client.

        Args:
            api_key: Gemini API key
            model_name: Model name (e.g., gemini-1.5-pro, gemini-1.5-flash)
            temperature: Temperature for response generation (0-2)
            max_tokens: Maximum tokens in response
        """
        self.api_key = api_key
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens

        # Configure genai
        genai.configure(api_key=api_key)
        logger.info(f"Initialized Gemini client with model: {model_name}")

    def generate(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Generate text response.

        Args:
            prompt: Input prompt
            temperature: Override default temperature
            max_tokens: Override default max_tokens

        Returns:
            Generated text
        """
        try:
            model = genai.GenerativeModel(
                model_name=self.model_name,
                generation_config=genai.types.GenerationConfig(
                    temperature=temperature or self.temperature,
                    max_output_tokens=max_tokens or self.max_tokens,
                ),
            )

            response = model.generate_content(prompt)
            logger.debug(f"Generated response with {len(response.text)} chars")
            return response.text
        except Exception as e:
            logger.error(f"Error generating content: {e}")
            raise

    def stream_generate(self, prompt: str):
        """
        Generate text response with streaming.

        Args:
            prompt: Input prompt

        Yields:
            Text chunks
        """
        try:
            model = genai.GenerativeModel(
                model_name=self.model_name,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=self.max_tokens,
                ),
            )

            response = model.generate_content(prompt, stream=True)
            for chunk in response:
                if chunk.text:
                    yield chunk.text
        except Exception as e:
            logger.error(f"Error in stream generation: {e}")
            raise

    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text.

        Args:
            text: Input text

        Returns:
            Number of tokens
        """
        try:
            model = genai.GenerativeModel(model_name=self.model_name)
            response = model.count_tokens(text)
            return response.total_tokens
        except Exception as e:
            logger.error(f"Error counting tokens: {e}")
            raise

    def chat_completion(
        self,
        messages: list,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Generate chat completion.

        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Override default temperature
            max_tokens: Override default max_tokens

        Returns:
            Generated response
        """
        try:
            model = genai.GenerativeModel(
                model_name=self.model_name,
                generation_config=genai.types.GenerationConfig(
                    temperature=temperature or self.temperature,
                    max_output_tokens=max_tokens or self.max_tokens,
                ),
            )

            # Convert messages to genai format
            chat_history = []
            for msg in messages[:-1]:  # All but last
                chat_history.append({
                    "role": msg.get("role", "user"),
                    "parts": [msg.get("content", "")],
                })

            chat = model.start_chat(history=chat_history)
            response = chat.send_message(messages[-1].get("content", ""))

            logger.debug("Generated chat completion")
            return response.text
        except Exception as e:
            logger.error(f"Error in chat completion: {e}")
            raise
