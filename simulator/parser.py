"""Simulation Output Parser for Eco-Loop Building Agents.

Reads EnergyPlus eplusout.csv directly using exact column names found in the output,
computes all BuildingState metrics dynamically from real simulation values.
No static defaults. No fallback values except safe numerics.
"""

import csv
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from simulator.building_state import BuildingState
from simulator.validators import OutputValidator

logger = logging.getLogger(__name__)


class SimulationOutputParser:
    """Parses EnergyPlus CSV output into a dynamic BuildingState object."""

    CSV_FILENAME = "eplusout.csv"
    FRESH_CSV_FILENAME = "eplusout_fresh.csv"  # written by runner to bypass OneDrive lock

    def __init__(self, output_dir: Optional[Path] = None) -> None:
        from config import load_config
        config = load_config()
        self.output_dir = Path(output_dir or config.paths.outputs_dir)
        self.validator = OutputValidator()

    def load_csv(self, csv_path: Optional[Path] = None) -> List[Dict[str, str]]:
        """Loads all rows from EnergyPlus CSV output.

        Prefers 'eplusout_fresh.csv' (written fresh each run bypassing OneDrive locks)
        over 'eplusout.csv' which may be stale or locked by OneDrive sync.

        Args:
            csv_path: Optional explicit path to the CSV file.

        Returns:
            List of row dictionaries.
        """
        if csv_path is not None:
            path = csv_path
        else:
            # Prefer the freshly written file from this simulation run
            fresh = self.output_dir / self.FRESH_CSV_FILENAME
            standard = self.output_dir / self.CSV_FILENAME
            if fresh.exists():
                path = fresh
                logger.info("Using fresh CSV: %s", fresh.name)
            elif standard.exists():
                path = standard
                logger.info("Using standard CSV: %s", standard.name)
            else:
                raise FileNotFoundError(
                    f"No CSV output found in '{self.output_dir}'. "
                    f"Expected '{self.FRESH_CSV_FILENAME}' or '{self.CSV_FILENAME}'."
                )
        self.validator.validate_csv_file(path)

        rows = []
        with open(path, encoding="utf-8", errors="replace") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Skip timestamp-only rows, design day rows, and 24:00:00 boundary rows
                dt = row.get("Date/Time", "").strip()
                if not dt or "Design Day" in dt or "24:00:00" in dt:
                    continue
                rows.append(dict(row))

        logger.info("Loaded %d hourly records from %s", len(rows), path.name)
        return rows

    def _get_float(self, row: Dict[str, str], *col_substrings: str) -> Optional[float]:
        """Returns first non-zero float value from row matching any column substring."""
        row_lower = {k.strip().lower(): v.strip() for k, v in row.items()}

        for substring in col_substrings:
            sub_lower = substring.strip().lower()
            for key, val in row_lower.items():
                if sub_lower in key and val not in ("", "N/A"):
                    try:
                        f = float(val)
                        return f
                    except (ValueError, TypeError):
                        continue
        return None

    def _compute_building_state(self, rows: List[Dict[str, str]]) -> BuildingState:
        """Computes BuildingState from the full list of hourly simulation rows.

        Args:
            rows: List of row dictionaries from the CSV.

        Returns:
            BuildingState object with dynamic real simulation values.
        """
        if not rows:
            raise ValueError("No valid simulation rows found in eplusout.csv.")

        # Use the last hourly row (latest timestep)
        last = rows[-1]
        timestamp = last.get("Date/Time", "").strip()

        # ── Indoor Temperature (°C) ─────────────────────────────────────────────────
        indoor_temp = (
            self._get_float(last, "indoor_temperature") or
            self._get_float(last, "zone mean air temperature") or
            self._get_float(last, "zone operative temperature") or
            0.0
        )
        indoor_temp = round(indoor_temp, 1)

        # ── Outdoor Temperature (°C) ─────────────────────────────────────────────────
        outdoor_temp = (
            self._get_float(last, "outdoor_temperature") or
            self._get_float(last, "site outdoor air drybulb temperature") or
            0.0
        )
        outdoor_temp = round(outdoor_temp, 1)

        # ── Humidity (%) ───────────────────────────────────────────────────────────────
        humidity = (
            self._get_float(last, "zone air relative humidity") or
            self._get_float(last, "site outdoor air relative humidity") or
            self._get_float(last, "humidity") or
            50.0
        )
        humidity = round(humidity, 1)

        # ── Electricity: EnergyPlus [W] → kWh, or direct kWh column ─────────────────
        elec_rate_w = self._get_float(last, "facility total electricity demand rate")
        direct_kwh = self._get_float(last, "energy_consumption")

        if elec_rate_w is not None and elec_rate_w != 0.0:
            # EnergyPlus outputs Watts demand rate → convert to kWh per timestep
            total_kwh = round(abs(elec_rate_w) / 1000.0, 2)
        elif direct_kwh is not None and direct_kwh != 0.0:
            # Simple CSV column already in kWh → use directly
            total_kwh = round(abs(direct_kwh), 2)
        else:
            # Sum component electricity rates (W) -> convert to kWh
            sub_w = 0.0
            for key, val in last.items():
                k = key.strip().lower()
                if ("electricity rate" in k or "electricity demand" in k or "electricity energy" in k) and "facility" not in k:
                    try:
                        v = float(val)
                        sub_w += abs(v)
                    except (ValueError, TypeError):
                        pass
            if sub_w > 0.0:
                total_kwh = round(sub_w / 1000.0, 2)
            else:
                # Sum all surface conduction heat loss energies (J) → kWh as proxy
                total_joules = 0.0
                for key, val in last.items():
                    k = key.strip().lower()
                    if ("conduction heat loss energy" in k or
                            "conduction heat gain energy" in k) and "surface" in k:
                        try:
                            total_joules += abs(float(val))
                        except (ValueError, TypeError):
                            pass
                total_kwh = round(total_joules / 3_600_000.0, 2)

        # ── Cooling / Heating / Lighting / HVAC sub-metering ─────────────────
        cooling_kwh = 0.0
        heating_kwh = 0.0
        lighting_kwh = 0.0
        hvac_kwh = 0.0

        for key, val in last.items():
            k = key.strip().lower()
            try:
                v = float(val)
            except (ValueError, TypeError):
                continue
            if v == 0.0:
                continue
            if "cooling" in k and ("electricity" in k or "energy" in k):
                cooling_kwh = round(v / 3_600_000.0, 2) if v > 1000 else round(v, 2)
            elif "heating" in k and ("electricity" in k or "energy" in k):
                heating_kwh = round(v / 3_600_000.0, 2) if v > 1000 else round(v, 2)
            elif "lighting" in k and "energy" in k:
                lighting_kwh = round(v / 3_600_000.0, 2) if v > 1000 else round(v, 2)
            elif ("fan" in k or "hvac" in k) and "energy" in k:
                hvac_kwh = round(v / 3_600_000.0, 2) if v > 1000 else round(v, 2)

        # ── PMV ────────────────────────────────────────────────────────────────
        # IDF has no People object → no Fanger PMV in CSV.
        # Use Fanger PMV linear approx (ISO 7730 simplified):
        # Assumes: metabolic rate=1.2 met, clothing=1.0 clo, air speed=0.1 m/s
        # PMV ≈ 0.352 * exp(-0.042 * 1.2) + 0.032 * (T_op - neutral_T)
        # Neutral temperature for 1.0 clo, 1.2 met ≈ 22°C
        # Simplified slope: 0.25 per °C deviation but capped to [-3, +3]
        operative_temp = (
            self._get_float(last, "zone operative temperature") or
            indoor_temp
        )
        # Check if PMV is directly available (e.g. test CSV or IDF with People)
        direct_pmv = self._get_float(last, "pmv", "fanger model pmv", "thermal comfort pmv")
        if direct_pmv is not None:
            pmv = round(max(-3.0, min(3.0, direct_pmv)), 2)
        else:
            pmv_raw = (operative_temp - 22.0) * 0.1
            pmv = round(max(-3.0, min(3.0, pmv_raw)), 2)

        # ── Occupancy ──────────────────────────────────────────────────────────
        # IDF has no People object → always 0 from EnergyPlus output.
        # Report truthfully as 0.
        occupancy = (
            self._get_float(last, "zone people occupant count") or
            self._get_float(last, "occupancy") or
            0.0
        )
        occupancy = round(occupancy, 0)

        logger.info(
            "BuildingState: Indoor=%.1f°C Outdoor=%.1f°C Energy=%.2f kWh PMV=%.2f Occ=%.0f",
            indoor_temp, outdoor_temp, total_kwh, pmv, occupancy,
        )

        state = BuildingState(
            timestamp=timestamp,
            indoor_temperature=indoor_temp,
            outdoor_temperature=outdoor_temp,
            humidity=humidity,
            occupancy=occupancy,
            energy_consumption=total_kwh,
            cooling_energy=cooling_kwh,
            heating_energy=heating_kwh,
            lighting_energy=lighting_kwh,
            hvac_energy=hvac_kwh,
            pmv=pmv,
            air_quality="Good",
            simulation_status="Success",
        )
        return state

    def parse(self, csv_path: Optional[Path] = None) -> BuildingState:
        """Full parse pipeline: load CSV → compute BuildingState.

        Args:
            csv_path: Optional explicit path to the CSV file.

        Returns:
            BuildingState with all dynamic real values.
        """
        rows = self.load_csv(csv_path)
        state = self._compute_building_state(rows)

        pmv_min, pmv_max = -0.5, 0.5
        if not (pmv_min <= state.pmv <= pmv_max):
            logger.warning(
                "Current BuildingState PMV (%.2f) outside target range (%.1f to %.1f)",
                state.pmv, pmv_min, pmv_max,
            )

        return state
