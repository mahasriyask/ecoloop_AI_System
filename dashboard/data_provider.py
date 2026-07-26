"""Data Provider for Eco-Loop Dashboard.

Safely loads and parses audit_log.json and audit_log.csv into structured dictionaries or DataFrames.
Handles missing files, corrupt JSON, and empty history gracefully.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

from config import load_config

logger = logging.getLogger(__name__)


class DataProvider:
    """Provides audit data and telemetry metrics to the dashboard layer."""

    def __init__(self, log_dir: Optional[Path] = None):
        config = load_config()
        self.log_dir = Path(log_dir or config.paths.logs_dir)
        self.json_path = self.log_dir / "audit_log.json"
        self.csv_path = self.log_dir / "audit_log.csv"

    def get_raw_audit_json(self) -> List[Dict[str, Any]]:
        """Loads and returns raw records from audit_log.json.

        Returns:
            List of audit log record dictionaries. Returns empty list on failure.
        """
        if not self.json_path.exists():
            logger.warning("Audit JSON log not found at %s", self.json_path)
            return []

        try:
            with open(self.json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                return []
        except json.JSONDecodeError as e:
            logger.error("Corrupt JSON audit log at %s: %s", self.json_path, e)
            return []
        except Exception as e:
            logger.error("Error reading audit log JSON: %s", e)
            return []

    def get_audit_dataframe(self) -> pd.DataFrame:
        """Flattens the raw JSON audit records into a clean Pandas DataFrame for analytical plotting.

        Returns:
            pd.DataFrame with cycle-level metrics.
        """
        records = self.get_raw_audit_json()
        if not records:
            return pd.DataFrame()

        rows = []
        for idx, rec in enumerate(records, start=1):
            b_state = rec.get("building_state", {})
            decision = rec.get("llm_decision", {})
            metrics = rec.get("metrics", {})
            exec_plan = rec.get("execution_plan", {})

            # Count total actions in the plan
            action_count = len(decision.get("actions", []))

            row = {
                "cycle": idx,
                "timestamp": rec.get("timestamp", ""),
                "plan_id": rec.get("plan_id", "N/A"),
                "model_name": rec.get("model_name", "llama-3.1-8b-instant"),
                "active_idf_version": rec.get("active_idf_version", "v001"),
                # Before metrics
                "indoor_temp": b_state.get("indoor_temperature", 0.0),
                "outdoor_temp": b_state.get("outdoor_temperature", 0.0),
                "humidity": b_state.get("humidity", 0.0),
                "occupancy": b_state.get("occupancy", 0.0),
                "energy_before": metrics.get("energy_before", b_state.get("energy_consumption", 0.0)),
                "pmv_before": metrics.get("pmv_before", b_state.get("pmv", 0.0)),
                # After metrics
                "energy_after": metrics.get("energy_after", 0.0),
                "pmv_after": metrics.get("pmv_after", 0.0),
                "temp_after": metrics.get("temp_after", 0.0),
                # Savings & Performance
                "energy_saving_pct": metrics.get("energy_saving_percent", 0.0),
                "execution_time_ms": metrics.get("execution_time_ms", 0.0),
                "simulation_time_ms": metrics.get("simulation_time_ms", 0.0),
                "rollback_status": metrics.get("rollback_status", "N/A"),
                # LLM metadata
                "confidence": decision.get("confidence", 0.0),
                "reasoning": decision.get("reasoning", ""),
                "comfort_impact": decision.get("comfort_impact", "Low"),
                "estimated_saving_llm": decision.get("estimated_energy_saving", 0.0),
                "action_count": action_count,
            }
            rows.append(row)

        return pd.DataFrame(rows)

    def get_latest_record(self) -> Optional[Dict[str, Any]]:
        """Returns the most recent cycle audit record."""
        records = self.get_raw_audit_json()
        if records:
            return records[-1]
        return None

    def is_orchestrator_running(self) -> bool:
        """Simple check to infer orchestrator activity based on fresh file modification."""
        if not self.json_path.exists():
            return False
        import time
        mtime = self.json_path.stat().st_mtime
        return (time.time() - mtime) < 30.0  # modified within 30 seconds
