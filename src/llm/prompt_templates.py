"""
Prompt templates for LLM interactions
"""

from typing import Dict, List, Optional


class PromptTemplate:
    """Manage prompt templates for different use cases."""

    @staticmethod
    def rag_prompt(
        context: str,
        query: str,
        system_instruction: Optional[str] = None,
    ) -> str:
        """
        Generate a RAG prompt with context.

        Args:
            context: Retrieved document context
            query: User query
            system_instruction: Optional system instruction

        Returns:
            Formatted prompt
        """
        system = system_instruction or (
            "You are a helpful assistant. Use the provided context to answer "
            "the user's question accurately and concisely. If the context "
            "doesn't contain relevant information, say so."
        )

        prompt = f"""System: {system}

Context:
{context}

Question: {query}

Answer:"""
        return prompt

    @staticmethod
    def summarization_prompt(text: str) -> str:
        """Generate a summarization prompt."""
        return f"""Please summarize the following text concisely:

{text}

Summary:"""

    @staticmethod
    def question_generation_prompt(context: str, num_questions: int = 3) -> str:
        """Generate a question generation prompt."""
        return f"""Generate {num_questions} relevant questions based on this text:

{context}

Questions:"""

    @staticmethod
    def classification_prompt(text: str, categories: List[str]) -> str:
        """Generate a classification prompt."""
        category_list = ", ".join(categories)
        return f"""Classify the following text into one of these categories: {category_list}

Text: {text}

Classification:"""

    @staticmethod
    def entity_extraction_prompt(text: str, entity_types: List[str]) -> str:
        """Generate an entity extraction prompt."""
        types_list = ", ".join(entity_types)
        return f"""Extract the following entity types from the text: {types_list}

Text: {text}

Entities:"""


class PromptBuilder:
    """Build custom prompts with template variables."""

    def __init__(self, template: str):
        """
        Initialize prompt builder.

        Args:
            template: Template string with {{ variable }} placeholders
        """
        self.template = template

    def build(self, **kwargs) -> str:
        """
        Build prompt by filling in variables.

        Args:
            **kwargs: Variables to fill in template

        Returns:
            Filled prompt
        """
        try:
            return self.template.format(**kwargs)
        except KeyError as e:
            raise ValueError(f"Missing template variable: {e}")

    def add_prefix(self, prefix: str) -> None:
        """Add a prefix to the template."""
        self.template = f"{prefix}\n\n{self.template}"

    def add_suffix(self, suffix: str) -> None:
        """Add a suffix to the template."""
        self.template = f"{self.template}\n\n{suffix}"
