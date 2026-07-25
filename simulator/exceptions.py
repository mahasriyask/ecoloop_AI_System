"""Custom exception hierarchy for the EnergyPlus Simulator engine.

Provides domain-specific exceptions for simulation execution, path validation,
building model validation, weather file handling, and output parsing validation.
"""


class EnergyPlusBaseException(Exception):
    """Base exception for all EnergyPlus simulator errors."""

    pass


class EnergyPlusNotFoundError(EnergyPlusBaseException):
    """Raised when the EnergyPlus executable cannot be located or executed."""

    pass


class SimulationFailedError(EnergyPlusBaseException):
    """Raised when an EnergyPlus simulation fails during execution."""

    pass


class InvalidIDFError(EnergyPlusBaseException):
    """Raised when an IDF building file is missing, invalid, or corrupted."""

    pass


class InvalidWeatherFileError(EnergyPlusBaseException):
    """Raised when an EPW weather file is missing, invalid, or corrupted."""

    pass


class InvalidOutputError(EnergyPlusBaseException):
    """Raised when EnergyPlus output files are missing, invalid, or unparseable."""

    pass


class MissingColumnError(InvalidOutputError):
    """Raised when required data columns are missing from simulation CSV outputs."""

    pass


class CorruptFileError(InvalidOutputError):
    """Raised when a simulation CSV output file is empty, corrupted, or unreadable."""

    pass
