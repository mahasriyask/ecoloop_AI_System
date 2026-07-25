"""Data models for building energy, comfort, weather, and occupancy metrics.

Provides immutable dataclasses for structured metric extraction.
Follows SOLID principles for clean domain modeling.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class EnergyMetrics:
    """Encapsulates energy consumption metrics (in kWh)."""

    total_energy_kwh: float = 0.0
    cooling_energy_kwh: float = 0.0
    heating_energy_kwh: float = 0.0
    lighting_energy_kwh: float = 0.0
    hvac_energy_kwh: float = 0.0


@dataclass(frozen=True)
class ComfortMetrics:
    """Encapsulates indoor environmental quality and thermal comfort metrics."""

    pmv: float = 0.0
    indoor_temperature_c: float = 24.0
    relative_humidity_pct: float = 50.0
    air_quality: str = "Good"


@dataclass(frozen=True)
class OccupancyMetrics:
    """Encapsulates building occupancy metrics."""

    occupancy_count: float = 0.0


@dataclass(frozen=True)
class WeatherMetrics:
    """Encapsulates outdoor weather environmental metrics."""

    outdoor_temperature_c: float = 20.0
    relative_humidity_pct: float = 50.0
    solar_radiation_w_m2: Optional[float] = None
