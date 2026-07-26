"""Stopping Conditions for Eco-Loop Orchestrator.

Evaluates hard limits (max cycles, timeouts, excessive failures) to safely
terminate the autonomous optimization loop.
"""

import logging
from dataclasses import dataclass
from typing import Optional

from config.settings import OrchestratorConfig
from orchestrator.evaluation_engine import EvaluationReport
from orchestrator.learning_state import LearningState

logger = logging.getLogger(__name__)


@dataclass
class StopReason:
    """Represents the reason the orchestrator stopped."""
    reason: str
    is_error: bool


class StoppingConditions:
    """Evaluates whether the orchestrator must stop due to limits or errors."""

    @classmethod
    def should_stop(
        cls, 
        state: LearningState, 
        config: OrchestratorConfig,
        report: Optional[EvaluationReport] = None
    ) -> Optional[StopReason]:
        """Returns a StopReason if a condition is met, otherwise None."""
        
        # 1. Max Cycles Reached
        if state.cycle_count >= config.max_cycles:
            logger.info("StoppingCondition: Maximum cycles reached (%d).", config.max_cycles)
            return StopReason(f"Maximum cycles reached ({config.max_cycles})", False)
            
        # 2. Max Runtime Exceeded
        if (state.total_runtime_ms / 1000.0) >= config.runtime_timeout_seconds:
            logger.info("StoppingCondition: Maximum runtime exceeded.")
            return StopReason("Maximum runtime exceeded", False)
            
        # 3. Too Many Failures
        if state.recent_failures >= config.retry_limits:
            logger.error("StoppingCondition: Retry limits exceeded (%d consecutive failures).", config.retry_limits)
            return StopReason(f"Exceeded retry limit ({config.retry_limits} failures)", True)
            
        # 4. Comfort Degradation (if report is provided)
        if report and report.pmv_delta >= abs(config.comfort_degradation_threshold):
            # E.g. if pmv shifts by 0.5, we consider comfort broken
            logger.warning("StoppingCondition: Comfort degradation threshold exceeded.")
            return StopReason("Comfort degradation threshold exceeded", False)
            
        return None
