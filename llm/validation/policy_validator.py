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

        if any(kw in dev for kw in ["ac", "cooling", "hvac", "thermostat"]):
            cls._validate_hvac_energy_efficiency(action, state)

    @classmethod
    def _validate_lighting(cls, action_val: str, occupancy: float) -> None:
        """Cannot turn OFF lights if occupancy > 0."""
        val_str = str(action_val).strip().upper()
        if val_str in ("OFF", "0", "FALSE") and occupancy > 0:
            logger.error("Policy violation: Lights OFF while occupancy = %s", occupancy)
            raise DecisionValidationError(
                f"Cannot turn Lighting OFF when occupancy is greater than zero (current: {occupancy})."
            )

    @classmethod
    def _validate_hvac_energy_efficiency(cls, action: Action, state: BuildingState) -> None:
        """Prevents lowering AC setpoint below indoor temperature when room is already cool/comfortable."""
        dev = str(action.device).strip().lower()
        param = str(action.parameter).strip().lower()
        if "setpoint" in param or "temperature" in param or "temp" in param:
            try:
                setpoint_val = float(action.value)
                if state.indoor_temperature <= 24.0 and setpoint_val < state.indoor_temperature:
                    logger.warning(
                        "Policy violation: Lowering AC setpoint to %.1f°C when indoor is %.1f°C",
                        setpoint_val,
                        state.indoor_temperature,
                    )
                    raise DecisionValidationError(
                        f"Energy reduction violation: Lowering AC setpoint to {setpoint_val:.1f}°C when indoor is already {state.indoor_temperature:.1f}°C increases energy consumption!"
                    )
            except ValueError:
                pass
