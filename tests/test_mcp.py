"""Unit tests for Model Context Protocol (MCP) server, registry, and validation."""

import pytest
from mcp.exceptions import ToolValidationError, UnknownToolError
from mcp.server import EcoLoopMCPServer
from mcp.tool_models import ToolRequest
from mcp.tool_registry import ToolRegistry
from mcp.tool_validator import ToolValidator


def test_tool_registry_initialization():
    registry = ToolRegistry()
    tools = registry.list_tools()
    tool_names = [t["name"] for t in tools]
    
    assert len(tools) == 10
    assert "set_ac_setpoint" in tool_names
    assert "set_heating_setpoint" in tool_names
    assert "list_available_tools" in tool_names


def test_tool_registry_unknown_tool():
    registry = ToolRegistry()
    with pytest.raises(UnknownToolError):
        registry.get_tool("unknown_tool_xyz")


def test_tool_validator_ac_setpoint_valid():
    req = ToolRequest(tool_name="set_ac_setpoint", arguments={"value": 24.0})
    assert ToolValidator.validate_request(req) is True


def test_tool_validator_ac_setpoint_invalid():
    req = ToolRequest(tool_name="set_ac_setpoint", arguments={"value": 15.0})
    with pytest.raises(ToolValidationError):
        ToolValidator.validate_request(req)


def test_tool_validator_fan_speed_valid():
    req = ToolRequest(tool_name="set_fan_speed", arguments={"speed": "MEDIUM"})
    assert ToolValidator.validate_request(req) is True


def test_tool_validator_fan_speed_invalid():
    req = ToolRequest(tool_name="set_fan_speed", arguments={"speed": "SUPER_TURBO"})
    with pytest.raises(ToolValidationError):
        ToolValidator.validate_request(req)


def test_mcp_server_list_tools():
    server = EcoLoopMCPServer()
    server.initialize()
    tools = server.list_tools()
    assert len(tools) == 10
    server.shutdown()


def test_mcp_server_execute_discovery_tool():
    server = EcoLoopMCPServer()
    server.initialize()
    result = server.execute_tool("list_available_tools")
    assert result.success is True
    assert result.status == "SUCCESS"
    assert "10 registered MCP tools" in result.message
    server.shutdown()
