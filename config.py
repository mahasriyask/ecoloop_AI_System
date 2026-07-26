"""Root configuration module proxy for Eco-Loop Building Agents.

Exposes configuration classes, factory methods, and top-level LLM configuration parameters.
"""

from config.settings import (
    AppConfig,
    ControllerConfig,
    LLMConfig,
    LoggingConfig,
    MCPConfig,
    OrchestratorConfig,
    PathConfig,
    SimulationConfig,
    load_config,
)

# Self-Hosted / Cloud OpenAI-Compatible LLM Configuration Defaults
LLM_API_BASE = "https://api.groq.com/openai/v1"
LLM_API_KEY = "YOUR_GROQ_API_KEY_HERE"
LLM_MODEL = "llama-3.1-8b-instant"
REQUEST_TIMEOUT = 60
MAX_RETRIES = 3
TEMPERATURE = 0.2
TOP_P = 0.9
MAX_TOKENS = 1024

__all__ = [
    "AppConfig",
    "ControllerConfig",
    "LLMConfig",
    "LoggingConfig",
    "MCPConfig",
    "OrchestratorConfig",
    "PathConfig",
    "SimulationConfig",
    "load_config",
    "LLM_API_BASE",
    "LLM_API_KEY",
    "LLM_MODEL",
    "REQUEST_TIMEOUT",
    "MAX_RETRIES",
    "TEMPERATURE",
    "TOP_P",
    "MAX_TOKENS",
]
