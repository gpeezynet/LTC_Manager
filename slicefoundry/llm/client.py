"""
LLM client abstraction supporting Anthropic and OpenAI.

Provides a unified interface for text generation with streaming support.
"""

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Iterator, Optional

from ..types import LLMProvider


@dataclass
class GenerationResult:
    """Result of a text generation request."""

    text: str
    input_tokens: int
    output_tokens: int
    model: str

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class LLMClient(ABC):
    """Abstract base class for LLM clients."""

    model: str
    provider: LLMProvider

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7,
    ) -> GenerationResult:
        """
        Generate text from a prompt.

        Args:
            prompt: The user prompt
            system: Optional system prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature

        Returns:
            GenerationResult with generated text and token counts
        """
        pass

    @abstractmethod
    def stream(
        self,
        prompt: str,
        system: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7,
    ) -> Iterator[str]:
        """
        Stream text generation.

        Args:
            prompt: The user prompt
            system: Optional system prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature

        Yields:
            Text chunks as they are generated
        """
        pass

    def estimate_tokens(self, text: str) -> int:
        """
        Estimate token count for text.

        This is a rough estimate. Override for provider-specific tokenization.
        """
        # Rough estimate: ~4 characters per token
        return len(text) // 4

    def estimate_cost(
        self,
        input_tokens: int,
        output_tokens: int,
    ) -> float:
        """
        Estimate cost in USD for a request.

        Override in subclasses with actual pricing.
        """
        # Default conservative estimate
        return (input_tokens * 0.003 + output_tokens * 0.015) / 1000


class AnthropicClient(LLMClient):
    """Anthropic Claude API client."""

    provider = LLMProvider.ANTHROPIC

    # Pricing per 1M tokens (as of 2024)
    PRICING = {
        "claude-opus-4-20250514": {"input": 15.0, "output": 75.0},
        "claude-sonnet-4-20250514": {"input": 3.0, "output": 15.0},
        "claude-3-5-sonnet-20241022": {"input": 3.0, "output": 15.0},
        "claude-3-haiku-20240307": {"input": 0.25, "output": 1.25},
    }

    def __init__(self, model: str = "claude-sonnet-4-20250514", api_key: Optional[str] = None):
        """
        Initialize the Anthropic client.

        Args:
            model: Model name (default: claude-sonnet-4-20250514)
            api_key: API key (defaults to ANTHROPIC_API_KEY env var)
        """
        try:
            import anthropic
        except ImportError:
            raise ImportError("anthropic package required. Install with: pip install anthropic")

        self.model = model
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")

        if not self.api_key:
            raise ValueError(
                "Anthropic API key required. Set ANTHROPIC_API_KEY environment variable "
                "or pass api_key parameter."
            )

        self.client = anthropic.Anthropic(api_key=self.api_key)

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7,
    ) -> GenerationResult:
        """Generate text using Claude."""
        messages = [{"role": "user", "content": prompt}]

        kwargs = {
            "model": self.model,
            "max_tokens": max_tokens,
            "messages": messages,
            "temperature": temperature,
        }

        if system:
            kwargs["system"] = system

        response = self.client.messages.create(**kwargs)

        return GenerationResult(
            text=response.content[0].text,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
            model=self.model,
        )

    def stream(
        self,
        prompt: str,
        system: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7,
    ) -> Iterator[str]:
        """Stream text generation using Claude."""
        messages = [{"role": "user", "content": prompt}]

        kwargs = {
            "model": self.model,
            "max_tokens": max_tokens,
            "messages": messages,
            "temperature": temperature,
        }

        if system:
            kwargs["system"] = system

        with self.client.messages.stream(**kwargs) as stream:
            for text in stream.text_stream:
                yield text

    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Estimate cost using Anthropic pricing."""
        pricing = self.PRICING.get(
            self.model,
            {"input": 3.0, "output": 15.0}  # Default to Sonnet pricing
        )

        input_cost = (input_tokens / 1_000_000) * pricing["input"]
        output_cost = (output_tokens / 1_000_000) * pricing["output"]

        return input_cost + output_cost


class OpenAIClient(LLMClient):
    """OpenAI API client."""

    provider = LLMProvider.OPENAI

    # Pricing per 1M tokens (as of 2024)
    PRICING = {
        "gpt-4-turbo": {"input": 10.0, "output": 30.0},
        "gpt-4": {"input": 30.0, "output": 60.0},
        "gpt-4o": {"input": 5.0, "output": 15.0},
        "gpt-4o-mini": {"input": 0.15, "output": 0.6},
        "gpt-3.5-turbo": {"input": 0.5, "output": 1.5},
    }

    def __init__(self, model: str = "gpt-4o", api_key: Optional[str] = None):
        """
        Initialize the OpenAI client.

        Args:
            model: Model name (default: gpt-4o)
            api_key: API key (defaults to OPENAI_API_KEY env var)
        """
        try:
            import openai
        except ImportError:
            raise ImportError("openai package required. Install with: pip install openai")

        self.model = model
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")

        if not self.api_key:
            raise ValueError(
                "OpenAI API key required. Set OPENAI_API_KEY environment variable "
                "or pass api_key parameter."
            )

        self.client = openai.OpenAI(api_key=self.api_key)

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7,
    ) -> GenerationResult:
        """Generate text using OpenAI."""
        messages = []

        if system:
            messages.append({"role": "system", "content": system})

        messages.append({"role": "user", "content": prompt})

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
        )

        return GenerationResult(
            text=response.choices[0].message.content,
            input_tokens=response.usage.prompt_tokens,
            output_tokens=response.usage.completion_tokens,
            model=self.model,
        )

    def stream(
        self,
        prompt: str,
        system: Optional[str] = None,
        max_tokens: int = 4096,
        temperature: float = 0.7,
    ) -> Iterator[str]:
        """Stream text generation using OpenAI."""
        messages = []

        if system:
            messages.append({"role": "system", "content": system})

        messages.append({"role": "user", "content": prompt})

        stream = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
            stream=True,
        )

        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Estimate cost using OpenAI pricing."""
        pricing = self.PRICING.get(
            self.model,
            {"input": 5.0, "output": 15.0}  # Default to GPT-4o pricing
        )

        input_cost = (input_tokens / 1_000_000) * pricing["input"]
        output_cost = (output_tokens / 1_000_000) * pricing["output"]

        return input_cost + output_cost


def create_client(
    model: str = "claude-sonnet-4-20250514",
    provider: Optional[LLMProvider] = None,
    api_key: Optional[str] = None,
) -> LLMClient:
    """
    Create an LLM client based on model name or provider.

    Args:
        model: Model name (auto-detects provider from name)
        provider: Explicit provider override
        api_key: API key (defaults to env var)

    Returns:
        Appropriate LLMClient instance
    """
    # Auto-detect provider from model name
    if provider is None:
        if model.startswith("claude"):
            provider = LLMProvider.ANTHROPIC
        elif model.startswith("gpt"):
            provider = LLMProvider.OPENAI
        else:
            # Default to Anthropic
            provider = LLMProvider.ANTHROPIC

    if provider == LLMProvider.ANTHROPIC:
        return AnthropicClient(model=model, api_key=api_key)
    elif provider == LLMProvider.OPENAI:
        return OpenAIClient(model=model, api_key=api_key)
    else:
        raise ValueError(f"Unknown provider: {provider}")
