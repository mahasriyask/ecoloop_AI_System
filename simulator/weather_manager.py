"""Weather Manager module for Eco-Loop Building Agents.

Manages EnergyPlus EPW weather files, header metadata extraction, validation,
and weather file switching support for climate scenarios.
Follows SOLID principles for weather data handling.
"""

from pathlib import Path
from typing import Any, Dict, Optional

from simulator.exceptions import InvalidWeatherFileError


class WeatherManager:
    """Validates and extracts metadata from EnergyPlus Weather (EPW) files."""

    def __init__(self, default_weather: Path) -> None:
        """Initializes WeatherManager with default EPW weather file.

        Args:
            default_weather: Path to default EPW weather file.
        """
        self.default_weather = Path(default_weather).resolve()

    def validate(self, weather_path: Optional[Path] = None) -> bool:
        """Validates that an EPW file exists, is non-empty, and has .epw extension.

        Args:
            weather_path: Path to EPW file. Defaults to default weather path.

        Returns:
            bool: True if valid.

        Raises:
            InvalidWeatherFileError: If file is missing or invalid.
        """
        target = Path(weather_path or self.default_weather).resolve()
        if not target.exists():
            raise InvalidWeatherFileError(
                f"Weather file does not exist: '{target}'"
            )
        if target.suffix.lower() != ".epw":
            raise InvalidWeatherFileError(
                f"File is not an EPW weather file: '{target}'"
            )
        if target.stat().st_size == 0:
            raise InvalidWeatherFileError(
                f"Weather file is empty: '{target}'"
            )
        return True

    def get_weather_info(
        self, weather_path: Optional[Path] = None
    ) -> Dict[str, Any]:
        """Extracts location and metadata header information from an EPW file.

        Args:
            weather_path: Path to EPW file. Defaults to default weather path.

        Returns:
            Dict[str, Any]: Extracted metadata (city, state_country, data_type,
            latitude, longitude, timezone, elevation).

        Raises:
            InvalidWeatherFileError: If file header cannot be parsed.
        """
        target = Path(weather_path or self.default_weather).resolve()
        self.validate(target)

        try:
            with open(target, "r", encoding="utf-8", errors="ignore") as f:
                first_line = f.readline()

            if not first_line.startswith("LOCATION"):
                raise InvalidWeatherFileError(
                    f"EPW file missing LOCATION header: '{target}'"
                )

            tokens = [t.strip() for t in first_line.split(",")]
            if len(tokens) < 10:
                raise InvalidWeatherFileError(
                    f"Invalid LOCATION line format in EPW: '{first_line.strip()}'"
                )

            return {
                "city": tokens[1],
                "state_country": tokens[2],
                "data_type": tokens[3],
                "wmo_number": tokens[4],
                "latitude": float(tokens[5]) if tokens[5] else None,
                "longitude": float(tokens[6]) if tokens[6] else None,
                "timezone": float(tokens[7]) if tokens[7] else None,
                "elevation": float(tokens[8]) if tokens[8] else None,
                "file_path": str(target),
            }
        except Exception as err:
            if isinstance(err, InvalidWeatherFileError):
                raise
            raise InvalidWeatherFileError(
                f"Error parsing EPW metadata from '{target}': {err}"
            ) from err
