"""Decision Policies module for Eco-Loop Building Agents.

Enforces domain safety and comfort policies for proposed LLM actions.
Prevents hazardous or non-compliant building parameter modifications.
Follows SOLID principles for single-responsibility policy enforcement.
"""

import logging
from typing import Any

from llm.exceptions import DecisionValidationError
from llm.models import LLMDecision
from simulator.building_state import BuildingState
from llm.validation.policy_validator import PolicyValidator

logger = logging.getLogger(__name__)


class DecisionPolicies:
    """Delegates policy validation to the multi-stage PolicyValidator."""
    
    MIN_PMV = -0.5
    MAX_PMV = 0.5

    @classmethod
    def validate_ac_setpoint(cls, setpoint: float) -> None:
        from llm.validation.safety_validator import SafetyValidator
        SafetyValidator._validate_ac_setpoint(setpoint)

    @classmethod
    def validate_lighting(cls, action_val: Any, occupancy: float) -> None:
        PolicyValidator._validate_lighting(action_val, occupancy)

    @classmethod
    def validate_actions(cls, actions: list, state: BuildingState) -> None:
        PolicyValidator.validate_actions(actions, state)

    @classmethod
    def validate_decision(
        cls, decision: LLMDecision, state: BuildingState
    ) -> bool:
        """Enforces all domain policies on an LLMDecision against the current BuildingState.

        Args:
            decision: LLMDecision instance.
            state: Current BuildingState instance.

        Returns:
            bool: True if decision passes all safety policies.

        Raises:
            DecisionValidationError: If any safety policy rule is violated.
        """
        # Validate PMV boundary constraint
        if not (cls.MIN_PMV <= state.pmv <= cls.MAX_PMV):
            logger.warning(
                "Current BuildingState PMV (%s) outside target range (%s to %s)",
                state.pmv,
                cls.MIN_PMV,
                cls.MAX_PMV,
            )

        for action in decision.actions:
            dev = action.device.strip().lower()
            param = action.parameter.strip().lower()
            val = action.value

            if "ac" in dev or "hvac" in dev or "thermostat" in dev:
                if "setpoint" in param or "temperature" in param:
                    try:
                        setpoint_float = float(val)
                        cls.validate_ac_setpoint(setpoint_float)
                    except ValueError:
                        raise DecisionValidationError(
                            f"Invalid numeric AC setpoint value: '{val}'"
                        )
                elif "fan" in param or "speed" in param:
                    cls.validate_fan_speed(str(val))

            elif "light" in dev:
                cls.validate_lighting(val, state.occupancy)

            elif "ventilation" in dev or "damper" in dev:
                if str(val).strip().upper() in ("OFF", "0"):
                    raise DecisionValidationError("Ventilation cannot be set below minimum safe level.")

        logger.info("Decision Validated against domain policies successfully.")
        return True
