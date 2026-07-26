"""Action Mapper module for Eco-Loop Building Agents.

Maps generic DeviceAction objects into concrete, executable ToolRequest objects for the MCP Server.
"""

import logging
from typing import Any, List

from controller.models import DeviceAction, ExecutionPlan
from mcp.tool_models import ToolRequest

logger = logging.getLogger(__name__)


class ActionMapper:
    """Translates generic device actions into executable MCP ToolRequests."""

    @classmethod
    def map_plan(cls, plan: ExecutionPlan) -> List[ToolRequest]:
        """Maps an ExecutionPlan into a list of ToolRequest instances.

        Args:
            plan: ExecutionPlan object from ExecutionPlanner.

        Returns:
            List[ToolRequest]: Executable MCP tool request objects.
        """
        requests: List[ToolRequest] = []
        for action in plan.actions:
            mapped_req = cls.map_action(action)
            if mapped_req:
                requests.append(mapped_req)
        logger.info("ActionMapper generated %d ToolRequests from ExecutionPlan.", len(requests))
        return requests

    @classmethod
    def map_decision(cls, decision: Any) -> List[ToolRequest]:
        """Maps an LLMDecision or object with actions into a list of ToolRequest instances."""
        actions = getattr(decision, "actions", [])
        requests: List[ToolRequest] = []
        for action in actions:
            mapped_req = cls.map_action(action)
            if mapped_req:
                requests.append(mapped_req)
        logger.info("ActionMapper generated %d ToolRequests from decision.", len(requests))
        return requests

    @classmethod
    def map_action(cls, action: DeviceAction) -> ToolRequest:
        """Maps an individual DeviceAction into a ToolRequest.

        Args:
            action: DeviceAction object.

        Returns:
            ToolRequest: Mapped tool request.
        """
        dev = str(action.device).strip().lower()
        param = str(action.parameter).strip().lower()
        val = action.value

        # 1. AC / Cooling
        if any(kw in dev for kw in ["ac", "cooling", "hvac", "thermostat"]):
            try:
                setpoint_val = float(val)
                return ToolRequest(tool_name="set_ac_setpoint", arguments={"value": setpoint_val})
            except (ValueError, TypeError):
                return ToolRequest(tool_name="set_ac_setpoint", arguments={"value": 28.0})

        # 2. Heating
        if "heating" in dev:
            try:
                setpoint_val = float(val)
                return ToolRequest(tool_name="set_heating_setpoint", arguments={"value": setpoint_val})
            except (ValueError, TypeError):
                return ToolRequest(tool_name="set_heating_setpoint", arguments={"value": 20.0})

        # 3. Fan
        if "fan" in dev or "fan" in param:
            return ToolRequest(tool_name="set_fan_speed", arguments={"speed": str(val)})

        # 4. Lighting
        if "light" in dev or "lighting" in dev or "light" in param:
            return ToolRequest(tool_name="set_lighting", arguments={"state": str(val)})

        # 5. Ventilation
        if "vent" in dev or "ventilation" in dev or "fresh_air" in dev:
            return ToolRequest(tool_name="set_ventilation", arguments={"rate": val})

        # Default fallback for AC setpoint if device is general
        logger.warning("Unmapped action device '%s' (param='%s'). Defaulting to set_ac_setpoint.", dev, param)
        return ToolRequest(tool_name="set_ac_setpoint", arguments={"value": val})
