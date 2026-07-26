"""Pure-Python ESO to CSV parser for EnergyPlus output files.

Bypasses OS Device Guard / AppLocker restrictions on ReadVarsESO.exe by converting
eplusout.eso directly into standard eplusout.csv format in pure Python.
"""

import csv
import logging
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


def convert_eso_to_csv(eso_path: Path, output_csv_path: Path) -> Path:
    """Parses an EnergyPlus .eso file and writes a standard CSV.

    Args:
        eso_path: Path to eplusout.eso.
        output_csv_path: Path to write destination CSV.

    Returns:
        Path: Path to created CSV file.
    """
    if not eso_path.exists():
        raise FileNotFoundError(f"ESO file not found at '{eso_path}'")

    dict_map: Dict[int, str] = {}
    time_series_data: List[Dict[str, Any]] = []
    current_row: Dict[str, Any] = {}
    current_time: str = ""

    reading_dictionary = True

    with open(eso_path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line_str = line.strip()
            if not line_str:
                continue

            parts = [p.strip() for p in line_str.split(",")]
            code = parts[0]

            if reading_dictionary:
                if code == "End of Data Dictionary":
                    reading_dictionary = False
                    continue
                if len(parts) >= 4 and code.isdigit():
                    var_id = int(code)
                    var_name = f"{parts[2]}:{parts[3]}" if len(parts) > 3 else parts[1]
                    # Clean up description comment
                    var_name = var_name.split("!")[0].strip()
                    dict_map[var_id] = var_name
            else:
                if code == "2" and len(parts) >= 5:
                    # New timestep marker
                    if current_row and current_time:
                        current_row["Date/Time"] = current_time
                        time_series_data.append(current_row)
                        current_row = {}
                    month, day, hour = parts[1], parts[2], parts[3]
                    current_time = f" {month:>2}/{day:>2}  {int(hour):02d}:00:00"
                elif code.isdigit():
                    var_id = int(code)
                    if var_id in dict_map and len(parts) >= 2:
                        try:
                            val = float(parts[1])
                            col_name = dict_map[var_id] + "(Hourly)"
                            current_row[col_name] = val
                        except ValueError:
                            pass

        if current_row and current_time:
            current_row["Date/Time"] = current_time
            time_series_data.append(current_row)

    if not time_series_data:
        raise ValueError(f"No numeric time series records extracted from '{eso_path}'")

    # Collect all unique headers preserving order
    all_headers = ["Date/Time"]
    for row in time_series_data:
        for key in row.keys():
            if key not in all_headers:
                all_headers.append(key)

    output_csv_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=all_headers)
        writer.writeheader()
        for row in time_series_data:
            writer.writerow(row)

    logger.info("Successfully converted ESO to CSV (%d records) -> %s", len(time_series_data), output_csv_path)
    return output_csv_path
