"""Optimization Cycle for Eco-Loop Orchestrator.

Implements the single-responsibility execution of one full optimization cycle.
(Parse -> State -> Reason -> Plan -> Execute -> Simulate -> Collect -> Audit).
"""

import logging
from typing import Tuple

from audit.decision_audit_logger import DecisionAuditLogger
from controller.building_controller import BuildingController
from controller.models import ExecutionMetrics
from llm.models import LLMDecision
from llm.reasoning_engine import ReasoningEngine
from simulator.building_state import BuildingState
from simulator.parser import SimulationOutputParser
from orchestrator.learning_state import LearningState
from orchestrator.evaluation_engine import EvaluationEngine, EvaluationReport

logger = logging.getLogger(__name__)


class OptimizationCycle:
    """Executes a single optimization iteration through the entire pipeline."""

    def __init__(
        self,
        controller: BuildingController,
        reasoner: ReasoningEngine,
        parser: SimulationOutputParser,
        logger: DecisionAuditLogger,
    ):
        self.controller = controller
        self.reasoner = reasoner
        self.parser = parser
        self.audit_logger = logger

    def run(self, learning_state: LearningState) -> Tuple[ExecutionMetrics, EvaluationReport]:
        """Executes one cycle.
        
        Returns:
            Tuple containing the ExecutionMetrics and the EvaluationReport.
        """
        logger.info("=== Starting Optimization Cycle %d ===", learning_state.cycle_count + 1)
        
        # 1. Parse Simulation Outputs -> Creates BuildingState
        current_state = self.parser.parse()
        cycle_num = learning_state.cycle_count + 1

        print(f"\n🔄 [Optimization Cycle {cycle_num}]")
        print(f"  • Telemetry   : Indoor = {current_state.indoor_temperature:.1f}°C | Outdoor = {current_state.outdoor_temperature:.1f}°C | Load = {current_state.energy_consumption:.2f} kWh | PMV = {current_state.pmv:+.2f} | Occ = {int(current_state.occupancy)}")

        # 2. Reason (Update Memory, Summary, Trend, Prompt, API, Decision, Policies)
        decision: LLMDecision = self.reasoner.generate_decision(current_state)

        actions_summary = ", ".join([f"{a.device} -> {a.value}" for a in decision.actions]) if decision.actions else "Maintain Current State"
        print(f"  • AI Decision : {actions_summary}")
        print(f"  • Reasoning   : \"{decision.reasoning[:120]}...\"")

        # 4. Execute (Plan, Verify, Map, Service, Simulate)
        metrics: ExecutionMetrics = self.controller.execute_decision(decision, current_state)

        # 5. Evaluate Cycle
        report = EvaluationEngine.evaluate(metrics, learning_state)

        sav_pct = report.total_energy_saving_percent
        status_icon = "🟢" if report.action_effectiveness in ("Effective", "Target Met") else "🎯" if report.action_effectiveness == "Converged" else "⚡"
        print(f"  • Simulation  : Energy Load = {metrics.energy_after:.2f} kWh | Saved = {sav_pct:+.1f}% | Status = {status_icon} {report.action_effectiveness}")

        # 6. Audit Logging
        from controller.execution_planner import ExecutionPlanner
        from controller.state_verifier import StateVerifier

        raw_plan = ExecutionPlanner.create_plan(decision)
        verified_plan = StateVerifier.verify_plan(raw_plan, current_state)
        verified_plan = type(verified_plan)(actions=verified_plan.actions, plan_id=metrics.plan_id, created_at=verified_plan.created_at)

        self.audit_logger.log_cycle(
            decision=decision,
            plan=verified_plan,
            state=current_state,
            metrics=metrics
        )

        return metrics, report
