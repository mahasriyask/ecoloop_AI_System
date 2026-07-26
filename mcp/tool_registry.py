"""Tool Registry module for Eco-Loop Building Agents.

Maintains the catalog of registered MCP building tools, signatures, and documentation.
"""

import logging
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from mcp.exceptions import UnknownToolError

logger = logging.getLogger(__name__)


@dataclass
class ToolDefinition:
    """Defines metadata for an MCP tool."""

    name: str
    description: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    handler: Optional[Callable[..., Any]] = None


class ToolRegistry:
    """Registry managing available MCP tools for building control."""

    def __init__(self) -> None:
        """Initializes empty ToolRegistry and registers standard tools."""
        self._tools: Dict[str, ToolDefinition] = {}
        self._register_default_definitions()

    def register(self, definition: ToolDefinition) -> None:
        """Registers a new tool definition.

        Args:
            definition: ToolDefinition instance.
        """
        self._tools[definition.name] = definition
        logger.info("Registered MCP tool: %s", definition.name)

    def get_tool(self, name: str) -> ToolDefinition:
        """Retrieves a registered tool definition by name.

        Args:
            name: Tool name.

        Returns:
            ToolDefinition: Found tool definition.

        Raises:
            UnknownToolError: If tool name is not registered.
        """
        if name not in self._tools:
            raise UnknownToolError(f"Tool '{name}' is not registered in the MCP ToolRegistry.")
        return self._tools[name]

    def list_tools(self) -> List[Dict[str, Any]]:
        """Returns list of registered tool schemas."""
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
            }
            for tool in self._tools.values()
        ]

    def bind_handler(self, name: str, handler: Callable[..., Any]) -> None:
        """Binds an execution handler function to a registered tool."""
        tool = self.get_tool(name)
        tool.handler = handler

    def _register_default_definitions(self) -> None:
        """Registers definitions for all 10 required MCP tools."""
        defaults = [
            ToolDefinition(
                name="set_ac_setpoint",
                description="Sets the cooling temperature setpoint for the building HVAC system (22.0°C–28.0°C).",
                parameters={"value": {"type": "number", "description": "Cooling setpoint in Celsius"}},
            ),
            ToolDefinition(
                name="set_heating_setpoint",
                description="Sets the heating temperature setpoint for the building HVAC system (18.0°C–24.0°C).",
                parameters={"value": {"type": "number", "description": "Heating setpoint in Celsius"}},
            ),
            ToolDefinition(
                name="set_fan_speed",
                description="Sets the HVAC fan speed mode (LOW, MEDIUM, HIGH).",
                parameters={"speed": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH"]}},
            ),
            ToolDefinition(
                name="set_lighting",
                description="Controls building lighting state (ON, OFF).",
                parameters={"state": {"type": "string", "enum": ["ON", "OFF"]}},
            ),
            ToolDefinition(
                name="set_ventilation",
                description="Controls building ventilation flow rate or state.",
                parameters={"rate": {"type": "string", "description": "Ventilation flow rate or mode"}},
            ),
            ToolDefinition(
                name="run_simulation",
                description="Executes an EnergyPlus simulation run on the updated IDF model.",
                parameters={},
            ),
            ToolDefinition(
                name="get_building_state",
                description="Returns the current telemetry BuildingState snapshot.",
                parameters={},
            ),
            ToolDefinition(
                name="reset_building",
                description="Resets the building IDF model back to baseline default.",
                parameters={},
            ),
            ToolDefinition(
                name="get_simulation_status",
                description="Returns status of the last EnergyPlus simulation run.",
                parameters={},
            ),
            ToolDefinition(
                name="list_available_tools",
                description="Returns list of all available MCP building tools and definitions.",
                parameters={},
            ),
        ]
        for tool_def in defaults:
            self.register(tool_def)
