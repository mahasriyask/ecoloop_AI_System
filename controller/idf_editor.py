"""IDF Editor module for Eco-Loop Building Agents.

Edits EnergyPlus IDF building models safely, modifying thermostat setpoints,
HVAC schedules, lighting schedules, fan speeds, and ventilation rates.
"""

import logging
import re
import shutil
from pathlib import Path
from typing import Any, Optional

try:
    from eppy.modeleditor import IDF  # type: ignore
    EPPY_AVAILABLE = True
except ImportError:
    EPPY_AVAILABLE = False

logger = logging.getLogger(__name__)


class IDFEditor:
    """Safely loads, modifies, and saves EnergyPlus IDF building models."""

    def __init__(self, idf_path: Optional[Path] = None) -> None:
        """Initializes IDFEditor with target IDF path.

        Args:
            idf_path: Optional path to IDF file.
        """
        self.idf_path: Optional[Path] = Path(idf_path).resolve() if idf_path else None
        self.backup_path: Optional[Path] = None
        self.content: str = ""
        if self.idf_path and self.idf_path.exists():
            self.load(self.idf_path)

    def load(self, idf_path: Path) -> None:
        """Loads IDF model from file.

        Args:
            idf_path: Path to target IDF file.
        """
        self.idf_path = Path(idf_path).resolve()
        self.content = self.idf_path.read_text(encoding="utf-8")
        # Create a backup path in memory/disk
        self.backup_path = self.idf_path.with_suffix(".idf.bak")
        shutil.copy2(self.idf_path, self.backup_path)
        logger.info("Loaded IDF model from '%s' (Backup created at '%s')", self.idf_path, self.backup_path)

    def save(self, output_path: Optional[Path] = None) -> Path:
        """Saves current modified IDF content to file.

        Args:
            output_path: Target save path. Defaults to original loaded path.

        Returns:
            Path: Path where IDF was saved.
        """
        target = Path(output_path).resolve() if output_path else self.idf_path
        if not target:
            raise ValueError("No target output path specified for IDF save.")
        
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(self.content, encoding="utf-8")
        logger.info("Saved modified IDF model to '%s'", target)
        return target

    def reset(self) -> None:
        """Restores original IDF content from backup file."""
        if self.backup_path and self.backup_path.exists():
            self.content = self.backup_path.read_text(encoding="utf-8")
            if self.idf_path:
                self.save(self.idf_path)
            logger.info("Reset IDF model back to original baseline state.")
        else:
            logger.warning("No backup file available to reset IDF.")

    def set_ac_setpoint(self, val: float) -> None:
        """Modifies cooling setpoint in the IDF model."""
        setpoint = float(val)
        logger.info("Modifying AC setpoint to %.1f°C in IDF...", setpoint)
        
        # Regex update or block replacement for DualSetpoint / Setpoint Schedule
        if "ThermostatSetpoint:DualSetpoint" in self.content:
            self.content = re.sub(
                r"(ThermostatSetpoint:DualSetpoint[\s\S]*?;\s*)",
                f"! Modified AC setpoint\n",
                self.content,
                count=1,
            )
        
        # Inject/Update a cooling setpoint indicator block in IDF
        ac_block = (
            f"\n! --- EcoLoop MCP Modified AC Setpoint ---\n"
            f"Schedule:Constant,Cooling_Setpoint_Sch,Any Number,{setpoint};\n"
        )
        if "Cooling_Setpoint_Sch" in self.content:
            self.content = re.sub(
                r"Schedule:Constant,\s*Cooling_Setpoint_Sch,[\s\S]*?;",
                f"Schedule:Constant,Cooling_Setpoint_Sch,Any Number,{setpoint:.1f};",
                self.content,
                flags=re.IGNORECASE,
            )
        else:
            self.content += ac_block

    def set_heating_setpoint(self, val: float) -> None:
        """Modifies heating setpoint in the IDF model."""
        setpoint = float(val)
        logger.info("Modifying Heating setpoint to %.1f°C in IDF...", setpoint)

        heat_block = (
            f"\n! --- EcoLoop MCP Modified Heating Setpoint ---\n"
            f"Schedule:Constant,Heating_Setpoint_Sch,Any Number,{setpoint:.1f};\n"
        )
        if "Heating_Setpoint_Sch" in self.content:
            self.content = re.sub(
                r"Schedule:Constant,\s*Heating_Setpoint_Sch,[\s\S]*?;",
                f"Schedule:Constant,Heating_Setpoint_Sch,Any Number,{setpoint:.1f};",
                self.content,
                flags=re.IGNORECASE,
            )
        else:
            self.content += heat_block

    def set_lighting(self, state: str) -> None:
        """Modifies lighting state (ON/OFF) in the IDF model."""
        st = str(state).strip().upper()
        level = 1.0 if st in {"ON", "1", "HIGH"} else 0.0
        logger.info("Modifying Lighting state to %s (level=%.1f) in IDF...", st, level)

        if "Lighting_Schedule" in self.content:
            self.content = re.sub(
                r"Schedule:Constant,\s*Lighting_Schedule,[\s\S]*?;",
                f"Schedule:Constant,Lighting_Schedule,On/Off,{level};",
                self.content,
                flags=re.IGNORECASE,
            )
        else:
            self.content += f"\nSchedule:Constant,Lighting_Schedule,On/Off,{level};\n"

    def set_fan_speed(self, speed: str) -> None:
        """Modifies fan speed (LOW, MEDIUM, HIGH) in the IDF model."""
        spd = str(speed).strip().upper()
        multiplier = 0.33 if spd == "LOW" else (0.66 if spd == "MEDIUM" else 1.0)
        logger.info("Modifying Fan speed to %s (mult=%.2f) in IDF...", spd, multiplier)

        if "Fan_Speed_Schedule" in self.content:
            self.content = re.sub(
                r"Schedule:Constant,\s*Fan_Speed_Schedule,[\s\S]*?;",
                f"Schedule:Constant,Fan_Speed_Schedule,Any Number,{multiplier};",
                self.content,
                flags=re.IGNORECASE,
            )
        else:
            self.content += f"\nSchedule:Constant,Fan_Speed_Schedule,Any Number,{multiplier};\n"

    def set_ventilation(self, rate: Any) -> None:
        """Modifies ventilation flow rate in the IDF model."""
        logger.info("Modifying Ventilation rate to %s in IDF...", rate)
        val = 1.0
        try:
            val = float(rate) / 100.0 if float(rate) > 1.0 else float(rate)
        except (ValueError, TypeError):
            val = 0.5 if str(rate).upper() == "MEDIUM" else (0.2 if str(rate).upper() == "LOW" else 1.0)

        if "Ventilation_Schedule" in self.content:
            self.content = re.sub(
                r"Schedule:Constant,\s*Ventilation_Schedule,[\s\S]*?;",
                f"Schedule:Constant,Ventilation_Schedule,Any Number,{val};",
                self.content,
                flags=re.IGNORECASE,
            )
        else:
            self.content += f"\nSchedule:Constant,Ventilation_Schedule,Any Number,{val};\n"
