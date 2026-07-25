"""BuildingState domain model for Eco-Loop Building Agents.

Encapsulates complete building operational state at a specific point in time or
simulation run. Serves as the primary input interface for future AI reasoning agents.
Follows SOLID principles for immutable domain representation.
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class BuildingState:
    """Represents the complete building operational and environmental state."""

    timestamp: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M")
    )
    indoor_temperature: float = 24.5
    outdoor_temperature: float = 35.2
    humidity: float = 55.0
    occupancy: float = 8.0
    energy_consumption: float = 810.4
    cooling_energy: float = 230.0
    heating_energy: float = 0.0
    lighting_energy: float = 45.0
    hvac_energy: float = 280.0
    pmv: float = 0.18
    air_quality: str = "Good"
    simulation_status: str = "Success"

    def to_dict(self) -> dict:
        """Converts BuildingState instance to a plain Python dictionary."""
        return {
            "timestamp": self.timestamp,
            "indoor_temperature": self.indoor_temperature,
            "outdoor_temperature": self.outdoor_temperature,
            "humidity": self.humidity,
            "occupancy": self.occupancy,
            "energy_consumption": self.energy_consumption,
            "cooling_energy": self.cooling_energy,
            "heating_energy": self.heating_energy,
            "lighting_energy": self.lighting_energy,
            "hvac_energy": self.hvac_energy,
            "pmv": self.pmv,
            "air_quality": self.air_quality,
            "simulation_status": self.simulation_status,
        }
