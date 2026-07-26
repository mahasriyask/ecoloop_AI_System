"""Tests for Module 6 Autonomous Orchestrator."""

import pytest
from unittest.mock import MagicMock

from config.settings import OrchestratorConfig
from orchestrator.autonomous_orchestrator import AutonomousOrchestrator
from orchestrator.learning_state import LearningState
from orchestrator.stopping_conditions import StoppingConditions
from orchestrator.evaluation_engine import EvaluationEngine, EvaluationReport
from orchestrator.convergence_monitor import ConvergenceMonitor, ConvergenceStatus
from controller.models import ExecutionMetrics


def test_learning_state_records_success():
    """Tests that LearningState correctly aggregates metrics on success."""
    state = LearningState()
    metrics = ExecutionMetrics(
        plan_id="test-plan-1",
        energy_before=100.0,
        energy_after=90.0,
        pmv_before=0.5,
        pmv_after=0.2,
        temp_before=24.0,
        temp_after=23.0,
        energy_saving_percent=10.0,
        execution_time_ms=10.0,
        simulation_time_ms=50.0,
        rollback_status="N/A"
    )
    
    state.record_success(plan=MagicMock(), metrics=metrics)
    
    assert state.cycle_count == 1
    assert state.total_runtime_ms == 60.0
    assert state.recent_failures == 0
    assert state.best_energy == 90.0
    assert state.best_pmv == 0.2


def test_stopping_conditions_max_cycles():
    """Tests stopping condition triggers on max cycles."""
    config = OrchestratorConfig(max_cycles=5)
    state = LearningState(cycle_count=5)
    
    reason = StoppingConditions.should_stop(state, config)
    assert reason is not None
    assert "Maximum cycles reached" in reason.reason
    assert not reason.is_error


def test_stopping_conditions_max_failures():
    """Tests stopping condition triggers on excessive failures."""
    config = OrchestratorConfig(retry_limits=3)
    state = LearningState(recent_failures=3)
    
    reason = StoppingConditions.should_stop(state, config)
    assert reason is not None
    assert "Exceeded retry limit" in reason.reason
    assert reason.is_error


def test_convergence_monitor_detects_stall():
    """Tests convergence monitor stops after N stalled cycles."""
    config = OrchestratorConfig(improvement_threshold_percent=1.0)
    state = LearningState()
    
    report_stalled = EvaluationReport(
        cycle_energy_saving_percent=0.5, # Below 1.0 threshold
        total_energy_saving_percent=5.0,
        pmv_delta=0.0,
        is_improving=False,
        action_effectiveness="Stalled",
        warnings=[]
    )
    
    status = ConvergenceMonitor.check_convergence(report_stalled, state, config)
    assert status == ConvergenceStatus.CONTINUE
    assert state.consecutive_stall_cycles == 1
    
    status = ConvergenceMonitor.check_convergence(report_stalled, state, config)
    assert status == ConvergenceStatus.CONTINUE
    assert state.consecutive_stall_cycles == 2
    
    status = ConvergenceMonitor.check_convergence(report_stalled, state, config)
    assert status == ConvergenceStatus.STOP
    assert state.consecutive_stall_cycles == 3
