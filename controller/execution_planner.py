"""Execution Planner module for Eco-Loop Building Agents.

Merges, prioritizes, and resolves conflicts in LLM actions before execution.
Produces an immutable ExecutionPlan object.
"""

import logging
from typing import Dict, List

from controller.models import DeviceAction, ExecutionPlan
from llm.models import Action, LLMDecision

logger = logging.getLogger(__name__)


class ExecutionPlanner:
    """Creates prioritized, deduplicated execution plans from AI decisions."""

    @classmethod
    def create_plan(cls, decision: LLMDecision) -> ExecutionPlan:
        """Transforms an LLMDecision into a validated ExecutionPlan.

        Args:
            decision: Validated LLMDecision object.

        Returns:
            ExecutionPlan: Deduplicated and conflict-resolved plan.
        """
        logger.info("ExecutionPlanner analyzing %d raw actions...", len(decision.actions))
        
        # 1. Convert legacy Action to DeviceAction
        device_actions = [cls._map_to_device_action(act) for act in decision.actions]
        
        # 2. Resolve conflicts (e.g. two setpoints for AC)
        resolved_actions = cls._resolve_conflicts(device_actions)
        
        # 3. Sort by priority
        sorted_actions = cls._sort_by_priority(resolved_actions)
        
        plan = ExecutionPlan(actions=sorted_actions)
        logger.info("ExecutionPlanner finalized plan '%s' with %d actions.", plan.plan_id, len(plan.actions))
        return plan

    @staticmethod
    def _map_to_device_action(action: Action) -> DeviceAction:
        """Maps an LLM Action object to a structured DeviceAction."""
        return DeviceAction(
            device=action.device,
            parameter=action.parameter,
            value=action.value,
            priority=action.priority,
            source="llm"
        )

    @staticmethod
    def _resolve_conflicts(actions: List[DeviceAction]) -> List[DeviceAction]:
        """Removes duplicate or conflicting actions, keeping the latest/highest priority.
        
        Uses a composite key (device + parameter + zone) to detect duplicates.
        """
        registry: Dict[str, DeviceAction] = {}
        for act in actions:
            # Create a unique key for the target property
            key = f"{act.device.lower()}_{act.parameter.lower()}_{act.zone.lower()}"
            
            if key in registry:
                logger.warning("ExecutionPlanner detected conflict for '%s'. Overwriting with newer action.", key)
            
            registry[key] = act
            
        return list(registry.values())

    @staticmethod
    def _sort_by_priority(actions: List[DeviceAction]) -> List[DeviceAction]:
        """Sorts actions by priority (HIGH > MEDIUM > LOW)."""
        priority_map = {"high": 0, "medium": 1, "low": 2}
        return sorted(actions, key=lambda x: priority_map.get(str(x.priority).lower(), 99))
