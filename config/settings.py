"""Configuration settings implementation for Eco-Loop Building Agents.

Provides structured configuration classes for simulation, LLM reasoning,
MCP server, building controller, logging, and application paths using pathlib.
Follows SOLID principles (Single Responsibility & Dependency Inversion).
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from simulator.paths import PathManager


@dataclass(frozen=True)
class PathConfig:
    """Encapsulates all workspace directory paths dynamically."""

    base_dir: Path
    config_dir: Path
    logs_dir: Path
    outputs_dir: Path
    prompts_dir: Path
    reports_dir: Path
    building_dir: Path
    baseline_dir: Path
    optimized_dir: Path

    @classmethod
    def create(cls, base_dir: Optional[Path] = None) -> "PathConfig":
        """Factory method to construct PathConfig relative to project base directory."""
        root = (base_dir or Path(__file__).resolve().parent.parent).resolve()
        return cls(
            base_dir=root,
            config_dir=root / "config",
            logs_dir=root / "logs",
            outputs_dir=root / "outputs",
            prompts_dir=root / "prompts",
            reports_dir=root / "reports",
            building_dir=root / "building",
            baseline_dir=root / "building" / "baseline",
            optimized_dir=root / "building" / "optimized",
        )


@dataclass(frozen=True)
class SimulationConfig:
    """Configuration for EnergyPlus simulator integration and output parsing."""

    energyplus_path: Path
    default_idf: Path
    default_weather: Path
    output_directory: Path
    time_step: int = 4
    csv_filename: str = "eplustbl.csv"
    history_size: int = 100

    @classmethod
    def create(cls, paths: PathConfig) -> "SimulationConfig":
        """Factory method constructing SimulationConfig using PathConfig defaults."""
        pm = PathManager.create(project_root=paths.base_dir)
        return cls(
            energyplus_path=pm.energyplus_executable,
            default_idf=paths.baseline_dir / "building.idf",
            default_weather=paths.baseline_dir / "weather.epw",
            output_directory=paths.outputs_dir,
        )


@dataclass(frozen=True)
class LLMConfig:
    """Configuration for self-hosted OpenAI-compatible LLM reasoning engine."""

    api_base: str = "https://api.groq.com/openai/v1"
    api_key: str = "YOUR_GROQ_API_KEY_HERE"
    model: str = "llama-3.1-8b-instant"
    request_timeout: int = 60
    max_retries: int = 3
    temperature: float = 0.2
    top_p: float = 0.9
    max_tokens: int = 1024
    system_prompt_path: Optional[Path] = None
    building_prompt_path: Optional[Path] = None

    @property
    def qwen_model(self) -> str:
        """Alias for model property for backward compatibility."""
        return self.model

    @property
    def LLM_API_BASE(self) -> str:
        return self.api_base

    @property
    def LLM_API_KEY(self) -> str:
        return self.api_key

    @property
    def LLM_MODEL(self) -> str:
        return self.model

    @property
    def REQUEST_TIMEOUT(self) -> int:
        return self.request_timeout

    @property
    def MAX_RETRIES(self) -> int:
        return self.max_retries

    @property
    def TEMPERATURE(self) -> float:
        return self.temperature

    @property
    def TOP_P(self) -> float:
        return self.top_p

    @property
    def MAX_TOKENS(self) -> int:
        return self.max_tokens


@dataclass(frozen=True)
class MCPConfig:
    """Configuration for Model Context Protocol (MCP) server integration."""

    server_name: str = "eco-loop-mcp"
    server_version: str = "1.0.0"
    host: str = "127.0.0.1"
    port: int = 8080
    debug_mode: bool = False


@dataclass(frozen=True)
class ControllerConfig:
    """Configuration for building state controller and action translation."""

    control_mode: str = "closed-loop"
    update_interval_seconds: int = 300
    temp_setpoint_min: float = 20.0
    temp_setpoint_max: float = 24.0

    @classmethod
    def create(cls, paths: PathConfig) -> "ControllerConfig":
        return cls()


@dataclass(frozen=True)
class LoggingConfig:
    """Configuration for structured system logging."""

    level: str = "INFO"
    file_name: str = "eco_loop.log"
    console_output: bool = True

    @classmethod
    def create(cls, paths: PathConfig) -> "LoggingConfig":
        return cls()


@dataclass(frozen=True)
class OrchestratorConfig:
    """Configuration for Autonomous Closed-Loop Orchestrator."""

    max_cycles: int = 10
    cycle_interval_seconds: int = 0
    improvement_threshold_percent: float = 0.1
    comfort_degradation_threshold: float = -0.5
    runtime_timeout_seconds: int = 3600
    retry_limits: int = 3

    @classmethod
    def create(cls) -> "OrchestratorConfig":
        """Factory method constructing default OrchestratorConfig."""
        return cls()


@dataclass(frozen=True)
class AppConfig:
    """Root application configuration container."""

    project_name: str = "Eco-Loop Building Agents"
    paths: PathConfig = field(default_factory=PathConfig.create)
    simulation: SimulationConfig = field(init=False)
    llm: LLMConfig = field(init=False)
    mcp: MCPConfig = field(default_factory=MCPConfig)
    controller: ControllerConfig = field(default_factory=ControllerConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    orchestrator: OrchestratorConfig = field(default_factory=OrchestratorConfig.create)

    def __post_init__(self) -> None:
        """Initialize dependant configuration fields."""
        import os
        api_key = os.getenv("GROQ_API_KEY") or os.getenv("LLM_API_KEY")
        object.__setattr__(
            self, "simulation", SimulationConfig.create(self.paths)
        )
        object.__setattr__(
            self, "llm", LLMConfig(api_key=api_key)
        )

    def ensure_directories_exist(self) -> None:
        """Ensures all configured directory paths exist on disk."""
        self.paths.logs_dir.mkdir(parents=True, exist_ok=True)
        self.paths.outputs_dir.mkdir(parents=True, exist_ok=True)
        self.paths.prompts_dir.mkdir(parents=True, exist_ok=True)
        self.paths.reports_dir.mkdir(parents=True, exist_ok=True)
        self.paths.building_dir.mkdir(parents=True, exist_ok=True)
        self.paths.baseline_dir.mkdir(parents=True, exist_ok=True)
        self.paths.optimized_dir.mkdir(parents=True, exist_ok=True)


def load_config(base_dir: Optional[Path] = None) -> AppConfig:
    """Factory function to load and initialize application configuration."""
    path_config = PathConfig.create(base_dir=base_dir)
    app_config = AppConfig(paths=path_config)
    app_config.ensure_directories_exist()
    return app_config
