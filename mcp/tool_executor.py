"""Tool Executor module for Eco-Loop Building Agents.

Executes MCP tool requests by validating inputs and delegating to registered handlers or BuildingController.
"""

import logging
import time
from typing import Any, Optional

from mcp.exceptions import ToolValidationError, UnknownToolError
from mcp.tool_models import ToolExecutionResult, ToolRequest
from mcp.tool_registry import ToolRegistry
from mcp.tool_validator import ToolValidator

logger = logging.getLogger(__name__)


class ToolExecutor:
    """Orchestrates validation and execution of MCP tool requests."""

    def __init__(self, registry: Optional[ToolRegistry] = None) -> None:
        """Initializes ToolExecutor with ToolRegistry.

        Args:
            registry: ToolRegistry instance.
        """
        self.registry = registry or ToolRegistry()
        self.validator = ToolValidator()

    def execute(self, request: ToolRequest) -> ToolExecutionResult:
        """Validates and executes a ToolRequest.

        Args:
            request: ToolRequest object.

        Returns:
            ToolExecutionResult: Result of execution.
        """
        start_time = time.time()
        tool_name = request.tool_name
        logger.info("ToolExecutor received request for tool '%s'", tool_name)

        try:
            # 1. Lookup Tool
            tool_def = self.registry.get_tool(tool_name)

            # 2. Validate Tool Request
            self.validator.validate_request(request)

            # 3. Execute Handler
            if tool_def.handler is None:
                # If no custom handler bound, check built-in response for discovery tools
                if tool_name == "list_available_tools":
                    res_data = self.registry.list_tools()
                    elapsed = round(time.time() - start_time, 3)
                    return ToolExecutionResult(
                        tool_name=tool_name,
                        status="SUCCESS",
                        success=True,
                        message=f"Retrieved {len(res_data)} registered MCP tools.",
                        execution_time=elapsed,
                    )
                raise UnknownToolError(f"No execution handler bound to tool '{tool_name}'.")

            result = tool_def.handler(request.arguments)
            elapsed = round(time.time() - start_time, 3)

            if isinstance(result, ToolExecutionResult):
                return result

            return ToolExecutionResult(
                tool_name=tool_name,
                status="SUCCESS",
                success=True,
                message=str(result),
                execution_time=elapsed,
            )

        except Exception as err:
            elapsed = round(time.time() - start_time, 3)
            logger.error("Tool execution failed for '%s': %s", tool_name, err)
            return ToolExecutionResult(
                tool_name=tool_name,
                status="FAILED",
                success=False,
                message=str(err),
                execution_time=elapsed,
            )
