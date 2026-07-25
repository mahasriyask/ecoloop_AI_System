"""Validators for EnergyPlus simulation output CSV files and records.

Validates CSV existence, required column headers, file corruption, and numeric sanity.
Follows SOLID principles for single-responsibility input validation.
"""

import logging
from pathlib import Path
from typing import Optional, Sequence

from simulator.exceptions import (
    CorruptFileError,
    InvalidOutputError,
    MissingColumnError,
)

logger = logging.getLogger(__name__)


class OutputValidator:
    """Validates simulation output files and dataset schema integrity."""

    @staticmethod
    def validate_csv_file(csv_path: Path) -> Path:
        """Validates that a CSV output file exists and is readable/non-empty.

        Args:
            csv_path: Path to CSV output file.

        Returns:
            Path: Resolved Path instance.

        Raises:
            InvalidOutputError: If file does not exist.
            CorruptFileError: If file is empty or corrupted.
        """
        path = Path(csv_path).resolve()
        if not path.exists():
            logger.error("Simulation output CSV file missing: '%s'", path)
            raise InvalidOutputError(f"Output CSV file does not exist: '{path}'")
        if path.stat().st_size == 0:
            logger.error("Simulation output CSV file is empty: '%s'", path)
            raise CorruptFileError(f"Output CSV file is empty (0 bytes): '{path}'")
        return path

    @staticmethod
    def validate_columns(
        columns: Sequence[str],
        required_columns: Sequence[str],
    ) -> bool:
        """Validates that all required columns are present in header.

        Args:
            columns: Actual CSV header columns.
            required_columns: Expected required column names.

        Returns:
            bool: True if valid.

        Raises:
            MissingColumnError: If one or more required columns are missing.
        """
        columns_lower = [col.strip().lower() for col in columns]
        missing = [
            req for req in required_columns if req.strip().lower() not in columns_lower
        ]
        if missing:
            logger.warning("Missing expected columns in output CSV: %s", missing)
            raise MissingColumnError(
                f"Required column(s) missing from CSV output: {missing}"
            )
        return True

    @staticmethod
    def sanitize_float(val: Optional[str], default: float = 0.0) -> float:
        """Safely parses float value, converting missing or corrupted text to default.

        Args:
            val: Raw value string.
            default: Fallback float value if conversion fails.

        Returns:
            float: Parsed float value.
        """
        if val is None or str(val).strip().lower() in ("", "nan", "null", "n/a", "none"):
            return default
        try:
            return float(str(val).strip())
        except (ValueError, TypeError):
            logger.warning(
                "Could not convert value '%s' to float. Using fallback %s",
                val,
                default,
            )
            return default
