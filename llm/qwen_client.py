"""Qwen Client backward-compatibility module for Eco-Loop Building Agents.

Encapsulates SelfHostedLLMClient for backward-compatible Qwen client interactions.
"""

from llm.api_client import SelfHostedLLMClient


class QwenClient(SelfHostedLLMClient):
    """Backward-compatible wrapper for SelfHostedLLMClient."""

    pass
