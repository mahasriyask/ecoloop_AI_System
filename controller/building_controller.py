"""Building Controller module for Eco-Loop Building Agents.

Orchestrates the entire autonomous execution cycle.
Coordinates ActionMapper, StateVerifier, ExecutionPlanner, and BuildingService.
"""

import logging
from pathlib import Path
from typing import Optional

from controller.action_mapper import ActionMapper
from controller.building_service import BuildingService
from controller.execution_planner import ExecutionPlanner
from controller.models import ExecutionMetrics
from controller.simulation_queue import SimulationQueue
from controller.state_verifier import StateVerifier
from llm.models import LLMDecision
from simulator.building_state import BuildingState
from simulator.paths import PathManager

logger = logging.getLogger(__name__)


class BuildingController:
    """Orchestrates the entire autonomous execution cycle."""

    def __init__(
        self,
        output_dir: Optional[Path] = None,
    ) -> None:
        pm = PathManager.create()
        self.idf_dir = pm.optimized_dir
        self.output_dir = Path(output_dir or pm.output_dir).resolve()
        
        self.sim_queue = SimulationQueue(max_workers=1)
        self.sim_queue.start()
        
        self.building_service = BuildingService(
            idf_dir=self.idf_dir,
            output_dir=self.output_dir,
            sim_queue=self.sim_queue
        )

    def execute_decision(self, decision: LLMDecision, current_state: BuildingState) -> ExecutionMetrics:
        """Executes the full pipeline for a single cycle.

        Args:
            decision: Validated LLMDecision object.
            current_state: The current BuildingState.

        Returns:
            ExecutionMetrics: The metrics from the execution cycle.
        """
        # 1. Plan
        raw_plan = ExecutionPlanner.create_plan(decision)
        
        # 2. Verify State (Prune redundant)
        verified_plan = StateVerifier.verify_plan(raw_plan, current_state)
        
        # 3. Map to ToolRequests
        tool_requests = ActionMapper.map_plan(verified_plan)
        
        if not tool_requests:
            logger.info("No actionable tool requests generated. Skipping simulation.")
            return ExecutionMetrics(
                plan_id=verified_plan.plan_id,
                energy_before=current_state.energy_consumption,
                energy_after=current_state.energy_consumption,
                pmv_before=current_state.pmv,
                pmv_after=current_state.pmv,
                temp_before=current_state.indoor_temperature,
                temp_after=current_state.indoor_temperature,
                energy_saving_percent=0.0,
                execution_time_ms=0.0,
                simulation_time_ms=0.0,
                rollback_status="N/A",
                warnings=["Skipped: No valid tool requests required."],
                simulation_output_path=self.output_dir
            )

        # 4. Delegate to Building Service for IDF Editing & Simulation
        metrics, _ = self.building_service.execute_plan(
            plan=verified_plan,
            tool_requests=tool_requests,
            energy_before=current_state.energy_consumption,
            pmv_before=current_state.pmv,
            temp_before=current_state.indoor_temperature
        )

        return metrics
