"""Simulation Manager module for Eco-Loop Building Agents.

Orchestrates IDFManager, WeatherManager, and EnergyPlusRunner to execute
baseline and custom building energy simulations.
Follows SOLID principles (Facade pattern & Dependency Injection).
"""

import shutil
from pathlib import Path
from typing import Optional

from simulator.energyplus_runner import EnergyPlusRunner, SimulationResult
from simulator.idf_manager import IDFManager
from simulator.paths import PathManager
from simulator.weather_manager import WeatherManager


class SimulationManager:
    """High-level orchestration manager for EnergyPlus simulations."""

    def __init__(
        self,
        runner: Optional[EnergyPlusRunner] = None,
        idf_manager: Optional[IDFManager] = None,
        weather_manager: Optional[WeatherManager] = None,
        path_manager: Optional[PathManager] = None,
    ) -> None:
        """Initializes SimulationManager with sub-component managers.

        Args:
            runner: EnergyPlus runner instance.
            idf_manager: IDF manager instance.
            weather_manager: Weather manager instance.
            path_manager: Path manager instance.
        """
        self.paths = path_manager or PathManager.create()
        self.runner = runner or EnergyPlusRunner(self.paths.energyplus_executable)
        self.idf_manager = idf_manager or IDFManager(
            baseline_idf=self.paths.baseline_dir / "building.idf",
            optimized_dir=self.paths.optimized_dir,
        )
        self.weather_manager = weather_manager or WeatherManager(
            default_weather=self.paths.baseline_dir / "weather.epw"
        )

    def clean_outputs(self, output_dir: Optional[Path] = None) -> None:
        """Cleans output directory by removing previous simulation artifacts.

        Args:
            output_dir: Target output directory. Defaults to configured outputs folder.
        """
        target_dir = Path(output_dir or self.paths.output_dir).resolve()
        if target_dir.exists():
            for item in target_dir.iterdir():
                if item.name == ".gitkeep":
                    continue
                try:
                    if item.is_file() or item.is_symlink():
                        item.unlink()
                    elif item.is_dir():
                        shutil.rmtree(item, ignore_errors=True)
                except Exception:
                    pass

    def run_baseline(
        self, output_dir: Optional[Path] = None
    ) -> SimulationResult:
        """Executes the baseline building simulation using baseline IDF and EPW.

        Args:
            output_dir: Destination output directory. Defaults to outputs folder.

        Returns:
            SimulationResult: Execution status and metadata.
        """
        baseline_idf = self.idf_manager.load()
        self.weather_manager.validate()
        target_output = Path(output_dir or self.paths.output_dir).resolve()
        self.clean_outputs(target_output)

        return self.runner.run(
            idf_path=baseline_idf,
            weather_path=self.weather_manager.default_weather,
            output_dir=target_output,
        )

    def run_custom(
        self,
        idf_path: Path,
        weather_path: Path,
        output_dir: Optional[Path] = None,
    ) -> SimulationResult:
        """Executes a simulation with specified custom IDF and weather files.

        Args:
            idf_path: Path to custom IDF model.
            weather_path: Path to custom EPW weather file.
            output_dir: Destination output directory. Defaults to outputs folder.

        Returns:
            SimulationResult: Execution status and metadata.
        """
        valid_idf = self.idf_manager.load(idf_path)
        self.weather_manager.validate(weather_path)
        target_output = Path(output_dir or self.paths.output_dir).resolve()
        self.clean_outputs(target_output)

        return self.runner.run(
            idf_path=valid_idf,
            weather_path=weather_path,
            output_dir=target_output,
        )
