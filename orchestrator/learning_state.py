"""Learning State module for Eco-Loop Orchestrator.

Maintains runtime memory of previous cycles, performance metrics, and convergence history.
Used by the evaluation engine and convergence monitor to track improvement.
"""

from dataclasses import dataclass, field
from typing import List, Optional

from controller.models import ExecutionMetrics, ExecutionPlan


@dataclass
class LearningState:
    """Runtime tracking of optimization cycle history."""

    cycle_count: int = 0
    total_runtime_ms: float = 0.0
    
    # History of metrics and plans for trend analysis
    metrics_history: List[ExecutionMetrics] = field(default_factory=list)
    plan_history: List[ExecutionPlan] = field(default_factory=list)
    
    # Recent failures tracking for backoff/retry
    recent_failures: int = 0
    total_failures: int = 0
    
    # Convergence tracking
    consecutive_stall_cycles: int = 0
    
    # Best known state (baseline is 0th cycle usually)
    initial_baseline_energy: Optional[float] = None
    best_energy: Optional[float] = None
    best_pmv: Optional[float] = None

    def record_success(self, plan: ExecutionPlan, metrics: ExecutionMetrics) -> None:
        """Records a successful optimization cycle."""
        self.cycle_count += 1
        self.total_runtime_ms += metrics.execution_time_ms + metrics.simulation_time_ms
        self.metrics_history.append(metrics)
        self.plan_history.append(plan)
        
        # Reset recent failures on success
        self.recent_failures = 0
        
        # Always bind initial_baseline_energy to the first cycle in history
        self.initial_baseline_energy = self.metrics_history[0].energy_before

        # Track best energy
        if self.best_energy is None or metrics.energy_after < self.best_energy:
            self.best_energy = metrics.energy_after
        
        # Track best PMV (closest to 0.0)
        if self.best_pmv is None or abs(metrics.pmv_after) < abs(self.best_pmv):
            self.best_pmv = metrics.pmv_after

    def record_failure(self) -> None:
        """Records a failure to manage retries."""
        self.recent_failures += 1
        self.total_failures += 1
        
    @property
    def latest_metrics(self) -> Optional[ExecutionMetrics]:
        """Returns the most recent execution metrics if available."""
        return self.metrics_history[-1] if self.metrics_history else None
