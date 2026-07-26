"""State Verifier module for Eco-Loop Building Agents.

Verifies requested execution plans against the current building state to prune unneeded actions.
"""

import logging
from typing import List

from controller.models import DeviceAction, ExecutionPlan
from simulator.building_state import BuildingState

logger = logging.getLogger(__name__)


class StateVerifier:
    """Verifies and prunes ExecutionPlan actions that are already satisfied by current state."""

    @classmethod
    def verify_plan(cls, plan: ExecutionPlan, state: BuildingState) -> ExecutionPlan:
        """Prunes actions from the plan that do not change the current building state.

        Args:
            plan: The immutable ExecutionPlan.
            state: The current BuildingState.

        Returns:
            ExecutionPlan: A new ExecutionPlan containing only required actions.
        """
        required_actions: List[DeviceAction] = []
        skipped_count = 0

        for action in plan.actions:
            if cls._is_action_required(action, state):
                required_actions.append(action)
            else:
                logger.info("StateVerifier skipping redundant action: %s", action.to_dict())
                skipped_count += 1

        if skipped_count > 0:
            logger.info("StateVerifier pruned %d redundant actions from plan '%s'.", skipped_count, plan.plan_id)

        # Return a new plan with the same ID but filtered actions
        return ExecutionPlan(
            actions=required_actions,
            plan_id=plan.plan_id,
            created_at=plan.created_at,
        )

    @staticmethod
    def _is_action_required(action: DeviceAction, state: BuildingState) -> bool:
        """Checks if a specific DeviceAction actually requires execution.
        
        Since BuildingState primarily tracks metrics rather than active setpoints,
        we use heuristics where possible, otherwise we default to True (execute).
        """
        dev = action.device.lower()
        param = action.parameter.lower()
        val = action.value

        # Lighting Check: If asking to turn OFF lights, but lighting_energy is already 0.0
        if "light" in dev:
            is_off_request = str(val).strip().upper() in {"OFF", "0"}
            if is_off_request and state.lighting_energy <= 0.1:
                return False  # Already off, skip

        # Heating Check: If asking to turn OFF heating, and heating_energy is 0.0
        if "heat" in dev and "state" in param:
            is_off_request = str(val).strip().upper() in {"OFF", "0"}
            if is_off_request and state.heating_energy <= 0.1:
                return False  # Already off, skip

        # Default: Always execute if we cannot safely verify it's redundant
        return True
