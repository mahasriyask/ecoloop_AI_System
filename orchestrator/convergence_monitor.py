"""Convergence Monitor for Eco-Loop Orchestrator.

Determines if the AI agent has reached an optimal state where further actions
yield diminishing returns or negative impacts.
"""

import logging
from enum import Enum

from config.settings import OrchestratorConfig
from orchestrator.evaluation_engine import EvaluationReport
from orchestrator.learning_state import LearningState

logger = logging.getLogger(__name__)


class ConvergenceStatus(Enum):
    """Indicates whether optimization should continue."""
    CONTINUE = "Continue"
    STOP = "Stop"


class ConvergenceMonitor:
    """Monitors cycle evaluations to detect when optimization stalls."""

    @classmethod
    def check_convergence(
        cls, 
        report: EvaluationReport, 
        state: LearningState, 
        config: OrchestratorConfig
    ) -> ConvergenceStatus:
        """Checks if the system has stopped improving over consecutive cycles."""
        
        # If energy saving is below threshold, increment stall counter
        if report.cycle_energy_saving_percent < config.improvement_threshold_percent:
            state.consecutive_stall_cycles += 1
            logger.info("ConvergenceMonitor: Cycle stalled. Consecutive stalls: %d", state.consecutive_stall_cycles)
        else:
            # Reset if we found a good improvement
            if state.consecutive_stall_cycles > 0:
                logger.info("ConvergenceMonitor: Improvement detected, resetting stall counter.")
            state.consecutive_stall_cycles = 0

        # Arbitrary rule: 3 consecutive cycles with no improvement = Convergence
        if state.consecutive_stall_cycles >= 3:
            logger.warning("ConvergenceMonitor: System has converged. No improvement in 3 cycles.")
            return ConvergenceStatus.STOP
            
        return ConvergenceStatus.CONTINUE
