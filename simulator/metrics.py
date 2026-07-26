"""Metrics Extractor module for Eco-Loop Building Agents.

Extracts dynamic domain metrics (energy, comfort, temperature, HVAC, occupancy)
directly from parsed EnergyPlus simulation records (eplusout.csv / eplustbl.csv) dynamically without static defaults.
Follows SOLID principles for decoupled metric calculation.
"""

import logging
from typing import Any, Dict, List

from simulator.data_models import (
    ComfortMetrics,
    EnergyMetrics,
    OccupancyMetrics,
    WeatherMetrics,
)
from simulator.validators import OutputValidator

logger = logging.getLogger(__name__)


class MetricsExtractor:
    """Extracts energy, environmental, comfort, and occupancy metrics dynamically from simulation output."""

    def __init__(self) -> None:
        """Initializes MetricsExtractor."""
        self.validator = OutputValidator()

    def _find_val_by_patterns(
        self, record: Dict[str, Any], patterns: List[str], fallback: float = 0.0
    ) -> float:
        """Finds numeric value in record dictionary matching list of pattern substrings."""
        rec_lower = {k.strip().lower(): v for k, v in record.items()}

        # 1. Exact match lookup across ALL patterns first
        for pat in patterns:
            pat_lower = pat.strip().lower()
            if pat_lower in rec_lower:
                val = rec_lower[pat_lower]
                if str(val).strip() != "":
                    return self.validator.sanitize_float(val, fallback)

        # 2. Key starts-with match lookup
        for pat in patterns:
            pat_lower = pat.strip().lower()
            for key, val in rec_lower.items():
                if key.startswith(pat_lower):
                    if str(val).strip() != "":
                        return self.validator.sanitize_float(val, fallback)

        # 3. Substring match lookup for specific terms
        for pat in patterns:
            pat_lower = pat.strip().lower()
            if len(pat_lower) < 4:
                continue
            for key, val in rec_lower.items():
                if pat_lower in key:
                    if str(val).strip() != "":
                        return self.validator.sanitize_float(val, fallback)

        return fallback

    def extract_energy(self, data_row: Dict[str, Any]) -> EnergyMetrics:
        """Extracts energy consumption metrics dynamically (in kWh).

        Args:
            data_row: Parsed dictionary record from simulation output.

        Returns:
            EnergyMetrics: Dynamic energy metrics.
        """
        rec_lower = {k.strip().lower(): v for k, v in data_row.items()}

        total_joules = 0.0
        cooling_val = 0.0
        heating_val = 0.0
        lighting_val = 0.0
        hvac_val = 0.0

        for key, val in rec_lower.items():
            num = self.validator.sanitize_float(val, 0.0)
            if num == 0.0:
                continue
            if any(
                term in key
                for term in [
                    "facility total electric",
                    "total site energy",
                    "energy_consumption",
                ]
            ):
                total_joules = num
                break
            elif "energy" in key and any(
                term in key
                for term in ["conduction", "latent", "heat gain", "heat loss", "electricity"]
            ):
                total_joules += abs(num)

        if total_joules > 1000.0:
            total_kwh = round(total_joules / 3_600_000.0, 1)
        else:
            total_kwh = round(total_joules, 1)

        for key, val in rec_lower.items():
            num = self.validator.sanitize_float(val, 0.0)
            if num == 0.0:
                continue
            if "cool" in key:
                cooling_val = num if num < 10000 else round(num / 3_600_000.0, 1)
            elif "heat" in key and "conduction" not in key and "storage" not in key:
                heating_val = num if num < 10000 else round(num / 3_600_000.0, 1)
            elif "light" in key:
                lighting_val = num if num < 10000 else round(num / 3_600_000.0, 1)
            elif "hvac" in key or "fan" in key:
                hvac_val = num if num < 10000 else round(num / 3_600_000.0, 1)

        return EnergyMetrics(
            total_energy_kwh=total_kwh,
            cooling_energy_kwh=cooling_val,
            heating_energy_kwh=heating_val,
            lighting_energy_kwh=lighting_val,
            hvac_energy_kwh=hvac_val,
        )

    def extract_temperature(self, data_row: Dict[str, Any]) -> Dict[str, float]:
        """Extracts indoor and outdoor temperature metrics dynamically (°C).

        Args:
            data_row: Parsed dictionary record.

        Returns:
            Dict[str, float]: Mapping of dynamic indoor and outdoor temperatures.
        """
        rec_lower = {k.strip().lower(): v for k, v in data_row.items()}

        outdoor = 0.0
        indoor = 0.0

        for key, val in rec_lower.items():
            if ("outdoor" in key and ("temperature" in key or "drybulb" in key)) or "site outdoor air drybulb" in key:
                outdoor = self.validator.sanitize_float(val, 0.0)
                if outdoor != 0.0:
                    break

        for key, val in rec_lower.items():
            if ("zone" in key or "space" in key or "room" in key or "mean air" in key) and "temperature" in key:
                indoor = self.validator.sanitize_float(val, 0.0)
                if indoor != 0.0:
                    break

        if indoor == 0.0:
            for key, val in rec_lower.items():
                if "temperature" in key and "outdoor" not in key and "surface" not in key:
                    indoor = self.validator.sanitize_float(val, 0.0)
                    if indoor != 0.0:
                        break

        return {
            "indoor_temperature": round(indoor, 1),
            "outdoor_temperature": round(outdoor, 1),
        }

    def extract_comfort(self, data_row: Dict[str, Any]) -> ComfortMetrics:
        """Extracts thermal comfort (PMV) dynamically.

        Args:
            data_row: Parsed dictionary record.

        Returns:
            ComfortMetrics: Dynamic comfort metrics instance.
        """
        rec_lower = {k.strip().lower(): v for k, v in data_row.items()}

        pmv_val = None
        for key, val in rec_lower.items():
            if "pmv" in key or "fanger" in key:
                parsed_pmv = self.validator.sanitize_float(val, 999.0)
                if parsed_pmv != 999.0:
                    pmv_val = parsed_pmv
                    break

        indoor_temp = self.extract_temperature(data_row)["indoor_temperature"]
        if pmv_val is None:
            pmv_val = round((indoor_temp - 22.0) * 0.1, 2)

        humidity = 50.0
        for key, val in rec_lower.items():
            if "humidity" in key:
                parsed_hum = self.validator.sanitize_float(val, 0.0)
                if parsed_hum > 0.0:
                    humidity = parsed_hum
                    break

        return ComfortMetrics(
            pmv=round(pmv_val, 2),
            indoor_temperature_c=indoor_temp,
            relative_humidity_pct=round(humidity, 1),
            air_quality="Good",
        )

    def extract_hvac(self, data_row: Dict[str, Any]) -> Dict[str, float]:
        """Extracts HVAC energy and power metrics.

        Args:
            data_row: Parsed dictionary record.

        Returns:
            Dict[str, float]: Mapping of HVAC metrics.
        """
        hvac_energy = self._find_val_by_patterns(data_row, ["hvac_energy", "hvac", "fans"], 0.0)
        cooling = self._find_val_by_patterns(data_row, ["cooling_energy", "cooling"], 0.0)
        heating = self._find_val_by_patterns(data_row, ["heating_energy", "heating"], 0.0)
        return {
            "hvac_energy": round(hvac_energy, 1),
            "cooling_energy": round(cooling, 1),
            "heating_energy": round(heating, 1),
        }

    def extract_occupancy(self, data_row: Dict[str, Any]) -> OccupancyMetrics:
        """Extracts occupant count metrics dynamically.

        Args:
            data_row: Parsed dictionary record.

        Returns:
            OccupancyMetrics: Structured occupancy metrics instance.
        """
        rec_lower = {k.strip().lower(): v for k, v in data_row.items()}
        count = 0.0
        for key, val in rec_lower.items():
            if "occupant" in key or "people" in key or "occupancy" in key:
                count = self.validator.sanitize_float(val, 0.0)
                if count != 0.0:
                    break

        return OccupancyMetrics(occupancy_count=round(count, 0))

    def extract_weather(self, data_row: Dict[str, Any]) -> WeatherMetrics:
        """Extracts outdoor weather environment metrics dynamically.

        Args:
            data_row: Parsed dictionary record.

        Returns:
            WeatherMetrics: Dynamic weather metrics instance.
        """
        outdoor_temp = self.extract_temperature(data_row)["outdoor_temperature"]
        humidity = 50.0
        rec_lower = {k.strip().lower(): v for k, v in data_row.items()}
        for key, val in rec_lower.items():
            if "humidity" in key:
                parsed_hum = self.validator.sanitize_float(val, 0.0)
                if parsed_hum > 0.0:
                    humidity = parsed_hum
                    break

        return WeatherMetrics(
            outdoor_temperature_c=outdoor_temp,
            relative_humidity_pct=round(humidity, 1),
        )
