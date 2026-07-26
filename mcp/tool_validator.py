"""Tool Validator module for Eco-Loop Building Agents.

Validates incoming tool requests against strict safety boundaries and supported parameter schemas.
Follows SOLID principles for single-responsibility input validation.
"""

import logging
from typing import Any, Dict

from mcp.exceptions import ToolValidationError
from mcp.tool_models import ToolRequest

logger = logging.getLogger(__name__)


class ToolValidator:
    """Validates tool execution arguments against engineering safety boundaries."""

    ALLOWED_COOLING_RANGE = (22.0, 28.0)
    ALLOWED_HEATING_RANGE = (18.0, 24.0)
    ALLOWED_FAN_SPEEDS = {"LOW", "MEDIUM", "HIGH", "1", "2", "3", "AUTO", "OFF"}
    ALLOWED_LIGHTING_STATES = {"ON", "OFF", "0", "1", "AUTO"}

    @classmethod
    def validate_request(cls, request: ToolRequest) -> bool:
        """Validates a ToolRequest instance.

        Args:
            request: ToolRequest to validate.

        Returns:
            bool: True if valid.

        Raises:
            ToolValidationError: If argument fails safety validation.
        """
        tool = request.tool_name
        args = request.arguments

        logger.info("Validating tool request: %s with args: %s", tool, args)

        if tool == "set_ac_setpoint":
            cls._validate_ac_setpoint(args)
        elif tool == "set_heating_setpoint":
            cls._validate_heating_setpoint(args)
        elif tool == "set_fan_speed":
            cls._validate_fan_speed(args)
        elif tool == "set_lighting":
            cls._validate_lighting(args)
        elif tool == "set_ventilation":
            cls._validate_ventilation(args)
        elif tool in {
            "run_simulation",
            "get_building_state",
            "reset_building",
            "get_simulation_status",
            "list_available_tools",
        }:
            # These tools require no complex parameter safety ranges
            pass
        else:
            raise ToolValidationError(f"Unknown tool requested: '{tool}'")

        return True

    @classmethod
    def _validate_ac_setpoint(cls, args: Dict[str, Any]) -> None:
        value = args.get("value") or args.get("setpoint")
        if value is None:
            raise ToolValidationError("Tool 'set_ac_setpoint' requires 'value' or 'setpoint' parameter.")
        try:
            val = float(value)
        except (ValueError, TypeError) as err:
            raise ToolValidationError(f"Invalid AC setpoint value '{value}'. Must be numeric.") from err

        min_val, max_val = cls.ALLOWED_COOLING_RANGE
        if not (min_val <= val <= max_val):
            raise ToolValidationError(
                f"AC setpoint {val}°C violates safe cooling range ({min_val}°C–{max_val}°C)."
            )

    @classmethod
    def _validate_heating_setpoint(cls, args: Dict[str, Any]) -> None:
        value = args.get("value") or args.get("setpoint")
        if value is None:
            raise ToolValidationError("Tool 'set_heating_setpoint' requires 'value' or 'setpoint' parameter.")
        try:
            val = float(value)
        except (ValueError, TypeError) as err:
            raise ToolValidationError(f"Invalid heating setpoint value '{value}'. Must be numeric.") from err

        min_val, max_val = cls.ALLOWED_HEATING_RANGE
        if not (min_val <= val <= max_val):
            raise ToolValidationError(
                f"Heating setpoint {val}°C violates safe heating range ({min_val}°C–{max_val}°C)."
            )

    @classmethod
    def _validate_fan_speed(cls, args: Dict[str, Any]) -> None:
        speed = str(args.get("speed") or args.get("value") or "").strip().upper()
        if not speed:
            raise ToolValidationError("Tool 'set_fan_speed' requires 'speed' or 'value' parameter.")
        if speed not in cls.ALLOWED_FAN_SPEEDS:
            raise ToolValidationError(
                f"Fan speed '{speed}' unsupported. Allowed speeds: {cls.ALLOWED_FAN_SPEEDS}"
            )

    @classmethod
    def _validate_lighting(cls, args: Dict[str, Any]) -> None:
        state = str(args.get("state") or args.get("value") or "").strip().upper()
        if not state:
            raise ToolValidationError("Tool 'set_lighting' requires 'state' or 'value' parameter.")
        if state not in cls.ALLOWED_LIGHTING_STATES:
            raise ToolValidationError(
                f"Lighting state '{state}' unsupported. Allowed states: {cls.ALLOWED_LIGHTING_STATES}"
            )

    @classmethod
    def _validate_ventilation(cls, args: Dict[str, Any]) -> None:
        rate = args.get("rate") or args.get("value")
        if rate is None:
            raise ToolValidationError("Tool 'set_ventilation' requires 'rate' or 'value' parameter.")
        try:
            val = float(rate)
            if val < 0.0 or val > 100.0:
                raise ToolValidationError(f"Ventilation rate {val}% out of range (0-100%).")
        except (ValueError, TypeError) as err:
            # Check string representation
            st_val = str(rate).strip().upper()
            if st_val not in {"LOW", "MEDIUM", "HIGH", "OFF", "ON", "AUTO"}:
                raise ToolValidationError(f"Invalid ventilation value '{rate}'.") from err
