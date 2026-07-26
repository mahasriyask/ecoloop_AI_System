"""Evaluation Engine for Eco-Loop Orchestrator.

Analyzes execution metrics across cycles to determine the effectiveness
of the AI agent's actions and overall system improvement.
"""

import logging
from dataclasses import dataclass
from typing import Optional

from orchestrator.learning_state import LearningState
from controller.models import ExecutionMetrics

logger = logging.getLogger(__name__)


@dataclass
class EvaluationReport:
    """Detailed analysis of a cycle's impact compared to history."""
    
    cycle_energy_saving_percent: float
    total_energy_saving_percent: float
    pmv_delta: float
    is_improving: bool
    action_effectiveness: str
    warnings: list


class EvaluationEngine:
    """Calculates historical improvement and cycle-to-cycle trends."""

    @classmethod
    def evaluate(cls, current_metrics: ExecutionMetrics, state: LearningState) -> EvaluationReport:
        """Evaluates the current metrics against the learning state history."""
        
        # Determine total energy saving compared to initial baseline energy
        baseline_energy = state.initial_baseline_energy or (
            state.metrics_history[0].energy_before if state.metrics_history else current_metrics.energy_before
        )
        total_saving_pct = 0.0
        if baseline_energy > 0:
            raw_saving = ((baseline_energy - current_metrics.energy_after) / baseline_energy) * 100.0
            total_saving_pct = max(-100.0, min(100.0, raw_saving))

        # Cycle-to-cycle savings
        cycle_saving_pct = current_metrics.energy_saving_percent
        
        # Comfort Delta (positive means PMV is getting larger/worse, negative means closer to 0)
        pmv_delta = abs(current_metrics.pmv_after) - abs(current_metrics.pmv_before)
        
        # Check if the system is generally improving
        # It is improving if we saved energy this cycle AND we didn't drastically ruin comfort
        is_improving = cycle_saving_pct > 0.05 and pmv_delta < 0.2
        
        if cycle_saving_pct <= 0.05:
            effectiveness = "Stalled (No significant energy saved)"
        elif pmv_delta >= 0.2:
            effectiveness = "Degraded (Comfort compromised)"
        else:
            effectiveness = "Effective"
            
        logger.info(
            "Evaluation: Cycle Saving: %.2f%%, Total Saving: %.2f%%, PMV Delta: %.2f, Status: %s",
            cycle_saving_pct, total_saving_pct, pmv_delta, effectiveness
        )

        return EvaluationReport(
            cycle_energy_saving_percent=cycle_saving_pct,
            total_energy_saving_percent=total_saving_pct,
            pmv_delta=pmv_delta,
            is_improving=is_improving,
            action_effectiveness=effectiveness,
            warnings=list(current_metrics.warnings)
        )
