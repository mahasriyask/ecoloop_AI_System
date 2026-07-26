"""Simulation Runner wrapper for Eco-Loop Building Agents.

Reuses the existing EnergyPlusRunner from Module 2 to execute updated simulations.
"""

import logging
from pathlib import Path
from typing import Optional

from simulator.energyplus_runner import EnergyPlusRunner, SimulationResult
from simulator.paths import PathManager

logger = logging.getLogger(__name__)


class SimulationRunner:
    """Wrapper around EnergyPlusRunner providing execution status and tracking."""

    def __init__(self, energyplus_path: Optional[Path] = None) -> None:
        """Initializes SimulationRunner with EnergyPlus executable path.

        Args:
            energyplus_path: Optional path to energyplus executable.
        """
        pm = PathManager.create()
        exec_path = energyplus_path or pm.energyplus_executable
        self.runner = EnergyPlusRunner(energyplus_executable=exec_path)
        self.last_result: Optional[SimulationResult] = None
        self._is_running = False

    def run(
        self,
        idf_path: Path,
        weather_path: Path,
        output_dir: Path,
    ) -> SimulationResult:
        """Executes EnergyPlus simulation on updated IDF model.

        Args:
            idf_path: Path to updated IDF file.
            weather_path: Path to EPW weather file.
            output_dir: Output directory path.

        Returns:
            SimulationResult: Result of simulation run.
        """
        logger.info("SimulationRunner starting EnergyPlus run on '%s'...", idf_path)
        self._is_running = True
        try:
            result = self.runner.run(
                idf_path=idf_path,
                weather_path=weather_path,
                output_dir=output_dir,
            )
            self.last_result = result
            logger.info("SimulationRunner completed successfully in %.2fs.", result.execution_time_seconds)
            return result
        finally:
            self._is_running = False

    def wait(self, timeout: float = 60.0) -> bool:
        """Waits for current simulation run to complete."""
        # Synchronous execution, already finished when run returns
        return not self._is_running

    def status(self) -> str:
        """Returns string description of current simulation status."""
        if self._is_running:
            return "RUNNING"
        if self.last_result is None:
            return "IDLE"
        return "SUCCESS" if self.last_result.success else "FAILED"
