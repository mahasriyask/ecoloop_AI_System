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

logger = logging.getLogger(__name__)


class DecisionPolicies:
    """Enforces safety rules and operating boundaries on LLM recommendations."""

    MIN_AC_SETPOINT = 22.0
    MAX_AC_SETPOINT = 28.0
    MIN_PMV = -0.5
    MAX_PMV = 0.5
    VALID_FAN_SPEEDS = {"low", "medium", "high"}

    @classmethod
    def validate_ac_setpoint(cls, setpoint: float) -> None:
        """Validates AC setpoint is within allowed range (22°C - 28°C).

        Args:
            setpoint: Proposed temperature setpoint float.

        Raises:
            DecisionValidationError: If setpoint is out of range.
        """
        if not (cls.MIN_AC_SETPOINT <= setpoint <= cls.MAX_AC_SETPOINT):
            logger.error("AC setpoint policy violation: %s°C", setpoint)
            raise DecisionValidationError(
                f"AC setpoint {setpoint}°C outside safe boundary ({cls.MIN_AC_SETPOINT}°C-{cls.MAX_AC_SETPOINT}°C)."
            )

    @classmethod
    def validate_lighting(cls, action_val: Any, occupancy: float) -> None:
        """Validates lighting controls (cannot turn OFF if occupancy > 0).

        Args:
            action_val: Lighting state value.
            occupancy: Current building occupant count.

        Raises:
            DecisionValidationError: If attempting to shut off lights with occupants present.
        """
        val_str = str(action_val).strip().upper()
        if val_str in ("OFF", "0", "FALSE") and occupancy > 0:
            logger.error("Lighting policy violation: Attempted lights OFF while occupancy = %s", occupancy)
            raise DecisionValidationError(
                f"Cannot turn Lighting OFF when occupancy is greater than zero (current: {occupancy})."
            )

    @classmethod
    def validate_fan_speed(cls, speed: str) -> None:
        """Validates fan speed parameter.

        Args:
            speed: Fan speed string.

        Raises:
            DecisionValidationError: If invalid fan speed.
        """
        s_lower = str(speed).strip().lower()
        if s_lower not in cls.VALID_FAN_SPEEDS:
            logger.error("Fan speed policy violation: %s", speed)
            raise DecisionValidationError(
                f"Fan speed must be one of {cls.VALID_FAN_SPEEDS}, got '{speed}'"
            )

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
