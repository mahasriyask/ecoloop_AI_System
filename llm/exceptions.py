"""Custom exception hierarchy for the LLM Reasoning Engine.

Provides domain-specific exceptions for Qwen client connections, prompt construction,
response parsing, and safety policy validations.
"""


class LLMBaseException(Exception):
    """Base exception for all LLM module errors."""

    pass


class QwenUnavailableError(LLMBaseException):
    """Raised when the Qwen LLM model endpoint is unreachable or unavailable."""

    pass


class PromptGenerationError(LLMBaseException):
    """Raised when structured prompt generation fails."""

    pass


class InvalidLLMResponseError(LLMBaseException):
    """Raised when LLM response is malformed, invalid JSON, or breaks schema."""

    pass


class DecisionValidationError(LLMBaseException):
    """Raised when an LLM decision fails safety policies or validation rules."""

    pass
