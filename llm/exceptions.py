"""Custom exception hierarchy for the LLM Reasoning Engine.

Provides domain-specific exceptions for self-hosted OpenAI-compatible LLM client connections,
prompt construction, response parsing, HTTP communications, and safety policy validations.
"""


class LLMBaseException(Exception):
    """Base exception for all LLM module errors."""

    pass


class LLMHTTPError(LLMBaseException):
    """Raised when an HTTP error status code is returned by the LLM endpoint."""

    def __init__(self, message: str, status_code: int = 500) -> None:
        super().__init__(message)
        self.status_code = status_code


class LLMConnectionTimeoutError(LLMBaseException):
    """Raised when a request to the LLM API endpoint times out."""

    pass


class LLMAuthenticationError(LLMHTTPError):
    """Raised when authentication with the LLM API endpoint fails (HTTP 401/403)."""

    pass


class LLMServerUnavailableError(LLMHTTPError):
    """Raised when the LLM server is unreachable or unavailable (HTTP 502/503/504)."""

    pass


class LLMRateLimitError(LLMHTTPError):
    """Raised when request is rate limited by the LLM server (HTTP 429)."""

    pass


class LLMInvalidJSONError(LLMBaseException):
    """Raised when the LLM server response contains invalid or malformed JSON."""

    pass


class QwenUnavailableError(LLMServerUnavailableError):
    """Backwards compatibility exception alias for Qwen endpoint unavailability."""

    pass


class PromptGenerationError(LLMBaseException):
    """Raised when structured prompt generation fails."""

    pass


class InvalidLLMResponseError(LLMInvalidJSONError):
    """Raised when LLM response is malformed, invalid JSON, or breaks schema."""

    pass


class DecisionValidationError(LLMBaseException):
    """Raised when an LLM decision fails safety policies or validation rules."""

    pass
