"""EcoLoop MCP Server module for Eco-Loop Building Agents.

Exposes building control capabilities as Model Context Protocol (MCP) tools.
Strictly handles tool execution without performing reasoning, prompt building, or LLM inference.
"""

import logging
from typing import Any, Dict, List, Optional

from mcp.tool_executor import ToolExecutor
from mcp.tool_models import ToolExecutionResult, ToolRequest
from mcp.tool_registry import ToolDefinition, ToolRegistry

logger = logging.getLogger(__name__)


class EcoLoopMCPServer:
    """Model Context Protocol (MCP) Tool Server for Building Control Execution."""

    def __init__(
        self,
        registry: Optional[ToolRegistry] = None,
        executor: Optional[ToolExecutor] = None,
    ) -> None:
        """Initializes EcoLoopMCPServer.

        Args:
            registry: ToolRegistry instance.
            executor: ToolExecutor instance.
        """
        self.registry = registry or ToolRegistry()
        self.executor = executor or ToolExecutor(registry=self.registry)
        self._is_initialized = False

    def initialize(self) -> None:
        """Initializes the MCP Server resources and tool bindings."""
        logger.info("Initializing EcoLoopMCPServer...")
        self.register_tools()
        self._is_initialized = True
        logger.info("EcoLoopMCPServer initialized successfully.")

    def register_tools(self) -> None:
        """Registers default and custom building control tools."""
        logger.info("Registering building tools with MCP server...")
        # Tools are pre-populated in registry upon creation

    def register_custom_tool(self, tool_def: ToolDefinition) -> None:
        """Registers a custom tool definition on the server."""
        self.registry.register(tool_def)

    def bind_tool_handler(self, tool_name: str, handler: Any) -> None:
        """Binds an execution handler function to a tool name."""
        self.registry.bind_handler(tool_name, handler)

    def execute_tool(self, tool_name: str, arguments: Optional[Dict[str, Any]] = None) -> ToolExecutionResult:
        """Executes a registered tool by name with arguments.

        Args:
            tool_name: Name of tool to execute.
            arguments: Arguments dictionary.

        Returns:
            ToolExecutionResult: Result of tool execution.
        """
        if not self._is_initialized:
            self.initialize()

        args = arguments or {}
        request = ToolRequest(tool_name=tool_name, arguments=args)
        logger.info("EcoLoopMCPServer executing tool: %s", tool_name)
        return self.executor.execute(request)

    def list_tools(self) -> List[Dict[str, Any]]:
        """Returns metadata list of all registered MCP tools."""
        return self.registry.list_tools()

    def shutdown(self) -> None:
        """Gracefully shuts down the MCP Server resources."""
        logger.info("Shutting down EcoLoopMCPServer...")
        self._is_initialized = False
        logger.info("EcoLoopMCPServer shutdown complete.")
