"""Metrics Collector module for Eco-Loop Building Agents.

Collects granular latency, energy savings, and comfort impact metrics 
after an execution cycle.
"""

import logging
from pathlib import Path
from typing import Optional

from controller.models import ExecutionMetrics

logger = logging.getLogger(__name__)


class MetricsCollector:
    """Calculates metrics comparing building state before and after execution."""

    @classmethod
    def collect(
        cls,
        plan_id: str,
        energy_before: float,
        energy_after: float,
        pmv_before: float,
        pmv_after: float,
        temp_before: float,
        temp_after: float,
        execution_time_ms: float,
        simulation_time_ms: float,
        rollback_status: str,
        warnings: list,
        simulation_output_path: Optional[Path] = None
    ) -> ExecutionMetrics:
        """Calculates differences and generates an ExecutionMetrics object."""
        
        # Calculate percentage savings (handle division by zero)
        if energy_before > 0:
            saving_pct = ((energy_before - energy_after) / energy_before) * 100.0
        else:
            saving_pct = 0.0

        metrics = ExecutionMetrics(
            plan_id=plan_id,
            energy_before=round(energy_before, 2),
            energy_after=round(energy_after, 2),
            pmv_before=round(pmv_before, 3),
            pmv_after=round(pmv_after, 3),
            temp_before=round(temp_before, 2),
            temp_after=round(temp_after, 2),
            energy_saving_percent=round(saving_pct, 2),
            execution_time_ms=round(execution_time_ms, 2),
            simulation_time_ms=round(simulation_time_ms, 2),
            rollback_status=rollback_status,
            warnings=warnings,
            simulation_output_path=simulation_output_path
        )
        
        logger.info("MetricsCollector: Energy Savings: %.2f%%, Time: %.2fms", saving_pct, execution_time_ms)
        return metrics
