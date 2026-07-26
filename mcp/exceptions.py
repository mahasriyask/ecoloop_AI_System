"""Custom exceptions for the Model Context Protocol (MCP) execution module."""


class MCPError(Exception):
    """Base exception for all MCP related errors."""
    pass


class UnknownToolError(MCPError):
    """Raised when an unrecognized tool name is requested."""
    pass


class ToolValidationError(MCPError):
    """Raised when tool arguments fail safety or format validation."""
    pass


class BuildingControllerError(MCPError):
    """Raised when building controller fails to execute an action."""
    pass


class SimulationExecutionError(MCPError):
    """Raised when an updated simulation run fails."""
    pass


class RollbackError(MCPError):
    """Raised when rolling back to a previous building model state fails."""
    pass
