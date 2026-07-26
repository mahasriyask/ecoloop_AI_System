"""Domain models for the Controller and Execution layer of Eco-Loop.

Defines immutable data structures for Device Actions, Execution Plans, and Metrics.
"""

import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class DeviceAction:
    """Represents a unified, generic action applied to a physical building device."""

    device: str
    parameter: str
    value: Any
    zone: str = "all"
    priority: str = "medium"
    source: str = "llm"
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "device": self.device,
            "parameter": self.parameter,
            "value": self.value,
            "zone": self.zone,
            "priority": self.priority,
            "source": self.source,
            "timestamp": self.timestamp,
        }


@dataclass(frozen=True)
class ExecutionPlan:
    """An immutable, prioritized list of actions to execute in a single cycle."""

    actions: List[DeviceAction]
    plan_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "created_at": self.created_at,
            "actions": [a.to_dict() for a in self.actions],
        }


@dataclass(frozen=True)
class ExecutionMetrics:
    """Rich metrics capturing the impact of an execution cycle."""

    plan_id: str
    energy_before: float
    energy_after: float
    pmv_before: float
    pmv_after: float
    temp_before: float
    temp_after: float
    energy_saving_percent: float
    execution_time_ms: float
    simulation_time_ms: float
    rollback_status: str
    warnings: List[str] = field(default_factory=list)
    simulation_output_path: Optional[Path] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "energy_before": self.energy_before,
            "energy_after": self.energy_after,
            "pmv_before": self.pmv_before,
            "pmv_after": self.pmv_after,
            "temp_before": self.temp_before,
            "temp_after": self.temp_after,
            "energy_saving_percent": self.energy_saving_percent,
            "execution_time_ms": self.execution_time_ms,
            "simulation_time_ms": self.simulation_time_ms,
            "rollback_status": self.rollback_status,
            "warnings": self.warnings,
            "simulation_output_path": str(self.simulation_output_path) if self.simulation_output_path else None,
        }
