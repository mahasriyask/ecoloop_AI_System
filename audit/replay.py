"""Audit Replay module for Eco-Loop Building Agents.

Allows re-executing past optimization cycles from the JSON audit log.
"""

import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any

from controller.building_controller import BuildingController
from llm.models import Action, LLMDecision
from simulator.building_state import BuildingState
from simulator.paths import PathManager

logger = logging.getLogger(__name__)


class AuditReplay:
    """Replays optimization cycles from audit logs."""

    def __init__(self, log_path: Optional[Path] = None):
        if not log_path:
            pm = PathManager.create()
            log_path = pm.log_dir / "audit_log.json"
            
        self.log_path = Path(log_path).resolve()
        self.controller = BuildingController()

    def replay_cycle(self, plan_id: str) -> None:
        """Finds a plan_id in the audit log and re-executes it through the BuildingController."""
        if not self.log_path.exists():
            logger.error("Replay failed: Audit log not found at %s", self.log_path)
            return
            
        with open(self.log_path, "r", encoding="utf-8") as f:
            try:
                records = json.load(f)
            except json.JSONDecodeError:
                logger.error("Replay failed: Corrupted audit log.")
                return

        target_record = next((r for r in records if r.get("plan_id") == plan_id), None)
        
        if not target_record:
            logger.error("Replay failed: plan_id '%s' not found in audit log.", plan_id)
            return
            
        logger.info("Found cycle '%s'. Initiating replay...", plan_id)
        
        # Reconstruct models
        decision_data = target_record["llm_decision"]
        actions = [
            Action(
                device=act["device"], 
                parameter=act["parameter"], 
                value=act["value"], 
                priority=act.get("priority", "medium")
            ) 
            for act in decision_data["actions"]
        ]
        
        decision = LLMDecision(
            reasoning=decision_data["reasoning"],
            confidence=decision_data["confidence"],
            priority=decision_data["priority"],
            estimated_energy_saving=decision_data["estimated_energy_saving"],
            comfort_impact=decision_data["comfort_impact"],
            actions=actions,
            timestamp=decision_data["timestamp"]
        )
        
        state_data = target_record["building_state"]
        state = BuildingState(**state_data)
        
        # Execute
        metrics = self.controller.execute_decision(decision, state)
        
        logger.info("Replay completed for cycle '%s'. New execution time: %.2fms", plan_id, metrics.execution_time_ms)
