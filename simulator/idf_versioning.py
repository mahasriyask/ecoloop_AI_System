"""IDF Versioning module for Eco-Loop Building Agents.

Manages immutable copies of the EnergyPlus IDF models. Ensures that building.idf
is never overwritten directly, instead creating versioned snapshots (v001, v002).
"""

import logging
import os
import shutil
from pathlib import Path

logger = logging.getLogger(__name__)


class IDFVersioning:
    """Manages versioned backups and creation of IDF simulation models."""

    @classmethod
    def get_latest_version(cls, directory: Path, base_name: str = "building") -> int:
        """Finds the highest version number currently in the directory."""
        if not directory.exists():
            return 0

        max_v = 0
        for file in directory.glob(f"{base_name}_v*.idf"):
            try:
                # building_v001.idf -> 001
                v_str = file.stem.split("_v")[-1]
                v_int = int(v_str)
                if v_int > max_v:
                    max_v = v_int
            except (ValueError, IndexError):
                continue
        return max_v

    @classmethod
    def create_next_version(cls, source_idf: Path, target_dir: Path, base_name: str = "building") -> Path:
        """Creates the next versioned copy of the IDF."""
        current_v = cls.get_latest_version(target_dir, base_name)
        next_v = current_v + 1
        
        new_name = f"{base_name}_v{next_v:03d}.idf"
        new_path = target_dir / new_name
        
        target_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_idf, new_path)
        logger.info("Created new IDF version: %s", new_path)
        
        return new_path

    @classmethod
    def rollback_to_previous(cls, target_dir: Path, base_name: str = "building") -> Path:
        """Finds the previous version of the IDF (for rollbacks)."""
        current_v = cls.get_latest_version(target_dir, base_name)
        if current_v <= 1:
            logger.warning("No previous versions available to rollback to.")
            # Default to v001 or building.idf depending on what exists
            return target_dir / f"{base_name}.idf"
            
        prev_v = current_v - 1
        prev_path = target_dir / f"{base_name}_v{prev_v:03d}.idf"
        logger.info("Rolling back to previous version: %s", prev_path)
        return prev_path
