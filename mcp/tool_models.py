"""Data models for Model Context Protocol (MCP) tool requests and execution results."""

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class ToolRequest:
    """Encapsulates a request to execute an MCP tool."""

    tool_name: str
    arguments: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)


@dataclass
class ToolExecutionResult:
    """Encapsulates the execution result of an MCP tool invocation."""

    tool_name: str
    status: str
    success: bool
    message: str
    execution_time: float
    timestamp: float = field(default_factory=time.time)
    updated_idf_path: Optional[Path] = None
    simulation_output_path: Optional[Path] = None

    def to_dict(self) -> Dict[str, Any]:
        """Serializes ToolExecutionResult to dictionary."""
        return {
            "tool_name": self.tool_name,
            "status": self.status,
            "success": self.success,
            "message": self.message,
            "execution_time": self.execution_time,
            "timestamp": self.timestamp,
            "updated_idf_path": str(self.updated_idf_path) if self.updated_idf_path else None,
            "simulation_output_path": str(self.simulation_output_path) if self.simulation_output_path else None,
        }
