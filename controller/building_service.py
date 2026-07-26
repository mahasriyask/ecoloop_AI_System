"""Building Service Layer for Eco-Loop.

Coordinates IDF editing, execution queueing, simulation running, and metrics collection.
Hides the implementation details of EnergyPlus from the higher-level BuildingController.
"""

import logging
import time
from pathlib import Path
from typing import List, Optional, Tuple

from controller.idf_editor import IDFEditor
from controller.metrics_collector import MetricsCollector
from controller.models import ExecutionMetrics, ExecutionPlan, DeviceAction
from controller.simulation_queue import SimulationQueue
from controller.simulation_runner import SimulationRunner
from mcp.tool_models import ToolRequest
from simulator.idf_versioning import IDFVersioning
from simulator.paths import PathManager

logger = logging.getLogger(__name__)


class BuildingService:
    """Facade for all physical building simulator operations."""

    def __init__(self, idf_dir: Path, output_dir: Path, sim_queue: SimulationQueue):
        pm = PathManager.create()
        self.idf_dir = idf_dir
        self.output_dir = output_dir
        self.sim_queue = sim_queue
        
        # Always store pristine baseline IDF and EPW paths from baseline_dir
        self.baseline_idf = pm.baseline_dir / "building.idf"
        self.epw_path = pm.baseline_dir / "weather.epw"
        self.active_idf = self.baseline_idf
            
        self.editor = IDFEditor(idf_path=self.active_idf)
        self.runner = SimulationRunner()

    def execute_plan(
        self, 
        plan: ExecutionPlan, 
        tool_requests: List[ToolRequest],
        energy_before: float,
        pmv_before: float,
        temp_before: float
    ) -> Tuple[ExecutionMetrics, List[ToolRequest]]:
        """Applies tool requests to a fresh copy of baseline IDF and enqueues a simulation run."""
        start_time = time.time()
        warnings = []
        rollback_status = "Not Triggered"
        
        # 1. ALWAYS create new version fresh from pristine baseline_idf (never from previously modified version)
        new_idf_path = IDFVersioning.create_next_version(self.baseline_idf, self.idf_dir, "building")
        self.active_idf = new_idf_path
        self.editor = IDFEditor(idf_path=self.active_idf)
        
        # 2. Apply modifications for this cycle
        try:
            for req in tool_requests:
                self._apply_tool_to_idf(req)
                
            self.editor.save()
            execution_time_ms = (time.time() - start_time) * 1000
            
            # 3. Queue Simulation Run with baseline EPW weather file
            sim_start = time.time()
            self.runner.run(self.active_idf, self.epw_path, self.output_dir)
            simulation_time_ms = (time.time() - sim_start) * 1000
            
            # Fetch actual metrics via parser
            from simulator.parser import SimulationOutputParser
            parser = SimulationOutputParser(self.output_dir)
            new_state = parser.parse()
            
            energy_after = new_state.energy_consumption
            pmv_after = new_state.pmv
            temp_after = new_state.indoor_temperature
            
        except Exception as e:
            logger.error("Simulation failed, initiating rollback to baseline: %s", e)
            rollback_status = "Successful"
            self.active_idf = self.baseline_idf
            self.editor = IDFEditor(idf_path=self.active_idf)
            execution_time_ms = (time.time() - start_time) * 1000
            simulation_time_ms = 0.0
            energy_after = energy_before
            pmv_after = pmv_before
            temp_after = temp_before
            warnings.append(str(e))

        metrics = MetricsCollector.collect(
            plan_id=plan.plan_id,
            energy_before=energy_before,
            energy_after=energy_after,
            pmv_before=pmv_before,
            pmv_after=pmv_after,
            temp_before=temp_before,
            temp_after=temp_after,
            execution_time_ms=execution_time_ms,
            simulation_time_ms=simulation_time_ms,
            rollback_status=rollback_status,
            warnings=warnings,
            simulation_output_path=self.output_dir
        )
        
        return metrics, tool_requests

    def _apply_tool_to_idf(self, req: ToolRequest) -> None:
        """Helper to map ToolRequest to IDFEditor methods."""
        if req.tool_name == "set_ac_setpoint":
            val = float(req.arguments["value"])
            self.editor.set_ac_setpoint(val)
            logger.info("BuildingService: Set AC setpoint to %.2f", val)
        elif req.tool_name == "set_heating_setpoint":
            val = float(req.arguments["value"])
            self.editor.set_heating_setpoint(val)
            logger.info("BuildingService: Set Heating setpoint to %.2f", val)
        elif req.tool_name == "set_lighting":
            val = str(req.arguments["state"]).upper()
            self.editor.set_lighting(val)
            logger.info("BuildingService: Set Lighting state to %s", val)
        elif req.tool_name == "set_fan_speed":
            # Simplified for IDFEditor which expects continuous variables
            logger.info("BuildingService: Fan speed set to %s (No-Op in basic IDFEditor)", req.arguments["speed"])
        elif req.tool_name == "set_ventilation":
            logger.info("BuildingService: Vent rate set to %s (No-Op in basic IDFEditor)", req.arguments["rate"])
        else:
            logger.warning("BuildingService: Unknown tool request '%s'", req.tool_name)
