"""Safety Validator for Eco-Loop Building Agents.

Enforces hard engineering constraints (e.g. valid temperature ranges, speeds).
"""

import logging
from typing import List

from llm.exceptions import DecisionValidationError
from llm.models import Action

logger = logging.getLogger(__name__)


class SafetyValidator:
    """Validates actions against hardware and engineering constraints."""

    MIN_AC_SETPOINT = 22.0
    MAX_AC_SETPOINT = 28.0
    MIN_HEATING_SETPOINT = 18.0
    MAX_HEATING_SETPOINT = 24.0
    VALID_FAN_SPEEDS = {"low", "medium", "high", "1", "2", "3", "auto", "off"}

    @classmethod
    def validate_actions(cls, actions: List[Action]) -> None:
        """Runs safety validation across all actions."""
        for action in actions:
            cls.validate_action(action)

    @classmethod
    def validate_action(cls, action: Action) -> None:
        """Validates a single Action object."""
        dev = str(action.device).strip().lower()
        param = str(action.parameter).strip().lower()

        if any(kw in dev for kw in ["ac", "cooling"]) and "setpoint" in param:
            cls._validate_ac_setpoint(action.value)
        elif "heat" in dev and "setpoint" in param:
            cls._validate_heating_setpoint(action.value)
        elif "fan" in dev:
            cls._validate_fan_speed(action.value)

    @classmethod
    def _validate_ac_setpoint(cls, setpoint: float) -> None:
        try:
            val = float(setpoint)
            if not (cls.MIN_AC_SETPOINT <= val <= cls.MAX_AC_SETPOINT):
                logger.error("Safety violation: AC setpoint %s°C out of bounds.", val)
                raise DecisionValidationError(
                    f"AC setpoint {val}°C outside safe boundary ({cls.MIN_AC_SETPOINT}°C-{cls.MAX_AC_SETPOINT}°C)."
                )
        except (ValueError, TypeError):
            raise DecisionValidationError(f"AC setpoint must be numeric, got '{setpoint}'")

    @classmethod
    def _validate_heating_setpoint(cls, setpoint: float) -> None:
        try:
            val = float(setpoint)
            if not (cls.MIN_HEATING_SETPOINT <= val <= cls.MAX_HEATING_SETPOINT):
                logger.error("Safety violation: Heating setpoint %s°C out of bounds.", val)
                raise DecisionValidationError(
                    f"Heating setpoint {val}°C outside safe boundary ({cls.MIN_HEATING_SETPOINT}°C-{cls.MAX_HEATING_SETPOINT}°C)."
                )
        except (ValueError, TypeError):
            raise DecisionValidationError(f"Heating setpoint must be numeric, got '{setpoint}'")

    @classmethod
    def _validate_fan_speed(cls, speed: str) -> None:
        if str(speed).strip().lower() not in cls.VALID_FAN_SPEEDS:
            raise DecisionValidationError(f"Invalid fan speed '{speed}'. Allowed: {cls.VALID_FAN_SPEEDS}")
