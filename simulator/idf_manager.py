"""IDF Manager module for Eco-Loop Building Agents.

Manages building model IDF files, baseline duplicating, creating optimized working copies,
and resetting optimized model states.
Follows SOLID principles for building file lifecycle management.
"""

import shutil
from pathlib import Path
from typing import Optional

from simulator.exceptions import InvalidIDFError


class IDFManager:
    """Manages loading, copying, editing, and resetting building IDF files."""

    def __init__(
        self,
        baseline_idf: Path,
        optimized_dir: Path,
    ) -> None:
        """Initializes IDFManager with baseline IDF path and optimized directory.

        Args:
            baseline_idf: Path to baseline IDF file.
            optimized_dir: Path to directory for optimized IDF working files.
        """
        self.baseline_idf = Path(baseline_idf).resolve()
        self.optimized_dir = Path(optimized_dir).resolve()
        self.optimized_dir.mkdir(parents=True, exist_ok=True)
        self.current_working_idf: Optional[Path] = None

    def load(self, idf_path: Optional[Path] = None) -> Path:
        """Loads and validates an IDF file.

        Args:
            idf_path: Path to IDF file. Defaults to baseline IDF path.

        Returns:
            Path: Resolved path to validated IDF file.

        Raises:
            InvalidIDFError: If IDF file does not exist or has invalid extension.
        """
        target = Path(idf_path or self.baseline_idf).resolve()
        if not target.exists():
            raise InvalidIDFError(f"IDF file does not exist: '{target}'")
        if target.suffix.lower() != ".idf":
            raise InvalidIDFError(f"File is not an IDF model: '{target}'")
        if target.stat().st_size == 0:
            raise InvalidIDFError(f"IDF file is empty: '{target}'")
        return target

    def copy_to_working(
        self, destination_path: Optional[Path] = None
    ) -> Path:
        """Duplicates the baseline IDF file to a working destination in optimized folder.

        Args:
            destination_path: Optional explicit destination path. Defaults to
                building/optimized/building_optimized.idf.

        Returns:
            Path: Resolved path to the duplicated working IDF file.
        """
        self.load(self.baseline_idf)
        dest = Path(
            destination_path
            or (self.optimized_dir / "building_optimized.idf")
        ).resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.baseline_idf, dest)
        self.current_working_idf = dest
        return dest

    def reset(self) -> Path:
        """Resets the optimized working IDF copy back to the baseline model state.

        Returns:
            Path: Resolved path to reset working IDF file.
        """
        return self.copy_to_working()

    def save(self, content: str, destination_path: Optional[Path] = None) -> Path:
        """Saves content string to an IDF file.

        Args:
            content: IDF raw string content.
            destination_path: Target destination path. Defaults to working IDF.

        Returns:
            Path: Resolved path to saved IDF file.

        Raises:
            InvalidIDFError: If content is empty or invalid.
        """
        if not content.strip():
            raise InvalidIDFError("Cannot save empty IDF content.")

        dest = Path(
            destination_path
            or self.current_working_idf
            or (self.optimized_dir / "building_optimized.idf")
        ).resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
        self.current_working_idf = dest
        return dest
