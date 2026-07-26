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
        logger.debug("OptimizationCycle: Built State -> Energy: %.2f, PMV: %.2f", current_state.energy_consumption, current_state.pmv)
        
        print("\n" + "=" * 50)
        print(f"  BEFORE: CYCLE {learning_state.cycle_count + 1} TELEMETRY METRICS     ")
        print("=" * 50)
        print(f"  Indoor Temperature  : {current_state.indoor_temperature:.1f}°C")
        print(f"  Outdoor Temperature : {current_state.outdoor_temperature:.1f}°C")
        print(f"  Energy Consumption  : {current_state.energy_consumption:.1f} kWh")
        print(f"  Occupancy Count     : {int(current_state.occupancy)} people")
        print(f"  Thermal Comfort PMV : {current_state.pmv:.2f}")
        print("==================================================\n")
        
        # 2. Reason (Update Memory, Summary, Trend, Prompt, API, Decision, Policies)
        decision: LLMDecision = self.reasoner.generate_decision(current_state)
        
        print("=" * 50)
        print(f"  AFTER: LLAMA 3.1 OPTIMIZATION RECOMMENDATIONS")
        print("=" * 50)
        print("Reasoning Summary:")
        print(f'  "{decision.reasoning}"\n')
        print("Recommended Control Actions:")
        for action in decision.actions:
            print(f"  • Device: {action.device} | Action: Adjust {action.parameter} to {action.value}")
        print(f"\n  Estimated Energy Saving : {decision.estimated_energy_saving}%")
        print(f"  Comfort Impact Level    : {decision.comfort_impact}")
        print(f"  AI Model Confidence     : {int(decision.confidence * 100)}%")
        print("==================================================\n")
        
        # 4. Execute (Plan, Verify, Map, Service, Simulate)
        # All handled within building_controller.execute_decision
        metrics: ExecutionMetrics = self.controller.execute_decision(decision, current_state)
        
        # 5. Evaluate Cycle
        report = EvaluationEngine.evaluate(metrics, learning_state)
        
        # 6. Audit Logging
        # We fetch the plan from the controller indirectly or we log it via the metrics (plan_id)
        # We need the execution plan, so let's import ExecutionPlanner locally to get the verified plan
        from controller.execution_planner import ExecutionPlanner
        from controller.state_verifier import StateVerifier
        
        raw_plan = ExecutionPlanner.create_plan(decision)
        verified_plan = StateVerifier.verify_plan(raw_plan, current_state)
        # Overwrite plan_id to match metrics just in case
        verified_plan = type(verified_plan)(actions=verified_plan.actions, plan_id=metrics.plan_id, created_at=verified_plan.created_at)

        self.audit_logger.log_cycle(
            decision=decision,
            plan=verified_plan,
            state=current_state,
            metrics=metrics
        )
        
        logger.info("=== Completed Optimization Cycle %d ===", learning_state.cycle_count + 1)
        return metrics, report
