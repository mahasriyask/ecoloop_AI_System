"""Policy Validator for Eco-Loop Building Agents.

Enforces business and contextual policies based on the current building state.
"""

import logging
from typing import List

from llm.exceptions import DecisionValidationError
from llm.models import Action
from simulator.building_state import BuildingState

logger = logging.getLogger(__name__)


class PolicyValidator:
    """Validates actions against contextual rules (occupancy, weather)."""

    @classmethod
    def validate_actions(cls, actions: List[Action], state: BuildingState) -> None:
        """Runs policy validation across all actions."""
        for action in actions:
            cls.validate_action(action, state)

    @classmethod
    def validate_action(cls, action: Action, state: BuildingState) -> None:
        """Validates a single Action object based on current state."""
        dev = str(action.device).strip().lower()

        if "light" in dev:
            cls._validate_lighting(action.value, state.occupancy)

    @classmethod
    def _validate_lighting(cls, action_val: str, occupancy: float) -> None:
        """Cannot turn OFF lights if occupancy > 0."""
        val_str = str(action_val).strip().upper()
        if val_str in ("OFF", "0", "FALSE") and occupancy > 0:
            logger.error("Policy violation: Lights OFF while occupancy = %s", occupancy)
            raise DecisionValidationError(
                f"Cannot turn Lighting OFF when occupancy is greater than zero (current: {occupancy})."
            )
