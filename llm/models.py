"""Dataclasses for LLM reasoning decisions and control actions.

Provides immutable structures for optimization decisions and control actions.
Follows SOLID principles for clean domain modeling.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List


@dataclass(frozen=True)
class Action:
    """Represents a specific control action recommendation for a building device."""

    device: str
    parameter: str
    value: Any
    priority: str = "medium"

    def to_dict(self) -> Dict[str, Any]:
        """Converts Action instance to dictionary."""
        return {
            "device": self.device,
            "parameter": self.parameter,
            "value": self.value,
            "priority": self.priority,
        }


@dataclass(frozen=True)
class LLMDecision:
    """Represents a validated LLM optimization decision and recommendation set."""

    reasoning: str
    confidence: float
    priority: str
    estimated_energy_saving: float
    comfort_impact: str
    actions: List[Action]
    timestamp: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M")
    )

    def to_dict(self) -> Dict[str, Any]:
        """Converts LLMDecision instance to dictionary."""
        return {
            "reasoning": self.reasoning,
            "confidence": self.confidence,
            "priority": self.priority,
            "estimated_energy_saving": self.estimated_energy_saving,
            "comfort_impact": self.comfort_impact,
            "actions": [act.to_dict() for act in self.actions],
            "timestamp": self.timestamp,
        }
