"""Simulator package for Eco-Loop Building Agents.

Encapsulates EnergyPlus simulation execution, IDF model management,
EPW weather file validation, dynamic path resolution, output parsing,
metrics extraction, BuildingState generation, and history tracking.
"""

from simulator.building_state import BuildingState
from simulator.data_models import (
    ComfortMetrics,
    EnergyMetrics,
    OccupancyMetrics,
    WeatherMetrics,
)
from simulator.energyplus_runner import EnergyPlusRunner, SimulationResult
from simulator.exceptions import (
    CorruptFileError,
    EnergyPlusBaseException,
    EnergyPlusNotFoundError,
    InvalidIDFError,
    InvalidOutputError,
    InvalidWeatherFileError,
    MissingColumnError,
    SimulationFailedError,
)
from simulator.history import HistoryManager
from simulator.idf_manager import IDFManager
from simulator.metrics import MetricsExtractor
from simulator.parser import SimulationOutputParser
from simulator.paths import PathManager
from simulator.simulation_manager import SimulationManager
from simulator.validators import OutputValidator
from simulator.weather_manager import WeatherManager

__all__ = [
    "EnergyPlusRunner",
    "SimulationResult",
    "IDFManager",
    "WeatherManager",
    "SimulationManager",
    "PathManager",
    "BuildingState",
    "SimulationOutputParser",
    "MetricsExtractor",
    "HistoryManager",
    "OutputValidator",
    "EnergyMetrics",
    "ComfortMetrics",
    "OccupancyMetrics",
    "WeatherMetrics",
    "EnergyPlusBaseException",
    "EnergyPlusNotFoundError",
    "SimulationFailedError",
    "InvalidIDFError",
    "InvalidWeatherFileError",
    "InvalidOutputError",
    "MissingColumnError",
    "CorruptFileError",
]
