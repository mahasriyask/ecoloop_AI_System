"""Centralized path management module for Eco-Loop Building Agents.

Encapsulates all workspace path calculations and EnergyPlus binary detection.
Prevents hardcoding paths across simulator, controller, and evaluation modules.
Follows SOLID principles for single-source path resolution.
"""

import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class PathManager:
    """Centralized manager providing resolved paths across the project."""

    project_root: Path
    energyplus_executable: Path
    building_dir: Path
    baseline_dir: Path
    optimized_dir: Path
    weather_dir: Path
    output_dir: Path
    log_dir: Path

    @classmethod
    def create(
        cls,
        project_root: Optional[Path] = None,
        energyplus_executable: Optional[Path] = None,
    ) -> "PathManager":
        """Factory method to construct PathManager with resolved default paths.

        Args:
            project_root: Optional project root path override.
            energyplus_executable: Optional explicit path to energyplus executable.

        Returns:
            PathManager instance with validated paths.
        """
        root = (project_root or Path(__file__).resolve().parent.parent).resolve()
        ep_exec = energyplus_executable or cls.find_energyplus_executable()

        return cls(
            project_root=root,
            energyplus_executable=ep_exec,
            building_dir=root / "building",
            baseline_dir=root / "building" / "baseline",
            optimized_dir=root / "building" / "optimized",
            weather_dir=root / "building" / "baseline",
            output_dir=root / "outputs",
            log_dir=root / "logs",
        )

    @staticmethod
    def find_energyplus_executable() -> Path:
        """Locates the EnergyPlus executable on the local environment.

        Returns:
            Path to energyplus executable.
        """
        path_exec = shutil.which("energyplus")
        if path_exec:
            return Path(path_exec).resolve()

        c_root = Path("C:/")
        if c_root.exists():
            ep_dirs = sorted(list(c_root.glob("EnergyPlusV*")), reverse=True)
            for ep_dir in ep_dirs:
                candidate = ep_dir / "energyplus.exe"
                if candidate.exists():
                    return candidate.resolve()

        return Path("C:/EnergyPlusV26-1-0/energyplus.exe")
