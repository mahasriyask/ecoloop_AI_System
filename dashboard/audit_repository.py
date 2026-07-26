"""Audit Repository module for Eco-Loop Dashboard.

Provides a robust repository abstraction layer over audit_log.json and audit_log.csv files.
Handles missing files, corrupt JSON, fallback demo dataset loading, and returns
strongly-typed pandas DataFrames and records.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

from config import load_config
from dashboard.dashboard_models import CycleSummary, SimulationMetrics

logger = logging.getLogger(__name__)


class AuditRepository:
    """Repository layer for audit logs with fallback and strong typing."""

    def __init__(self, log_dir: Optional[Path] = None):
        config = load_config()
        self.log_dir = Path(log_dir or config.paths.logs_dir)
        self.json_path = self.log_dir / "audit_log.json"
        self.csv_path = self.log_dir / "audit_log.csv"
        self.demo_json_path = Path(__file__).parent / "demo_data.json"

    def is_demo_mode(self) -> bool:
        """Returns True if the live audit log does not exist or is empty."""
        if not self.json_path.exists():
            return True
        records = self.get_raw_records()
        return len(records) == 0

    def get_raw_records(self) -> List[Dict[str, Any]]:
        """Loads raw JSON audit records safely, falling back to demo_data.json if needed."""
        target_path = self.json_path if self.json_path.exists() else self.demo_json_path

        if not target_path.exists():
            logger.warning("Neither audit_log.json nor demo_data.json exists at %s", target_path)
            return []

        try:
            with open(target_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                return []
        except (json.JSONDecodeError, OSError) as e:
            logger.error("Failed reading audit JSON log from %s: %s", target_path, e)
            if target_path != self.demo_json_path and self.demo_json_path.exists():
                logger.info("Falling back to demo dataset...")
                try:
                    with open(self.demo_json_path, "r", encoding="utf-8") as df_file:
                        return json.load(df_file)
                except Exception as demo_err:
                    logger.error("Failed loading demo dataset: %s", demo_err)
            return []

    def get_audit_dataframe(self) -> pd.DataFrame:
        """Flattens audit JSON into a Pandas DataFrame."""
        records = self.get_raw_records()
        if not records:
            return pd.DataFrame()

        rows = []
        for idx, rec in enumerate(records, start=1):
            b_state = rec.get("building_state", {})
            decision = rec.get("llm_decision", {})
            metrics = rec.get("metrics", {})
            exec_plan = rec.get("execution_plan", {})
            actions = decision.get("actions", [])

            row = {
                "cycle": idx,
                "timestamp": rec.get("timestamp", ""),
                "plan_id": rec.get("plan_id", "N/A"),
                "model_name": rec.get("model_name", "llama-3.1-8b-instant"),
                "active_idf_version": rec.get("active_idf_version", "v001"),
                "indoor_temp": b_state.get("indoor_temperature", 0.0),
                "outdoor_temp": b_state.get("outdoor_temperature", 0.0),
                "humidity": b_state.get("humidity", 0.0),
                "occupancy": b_state.get("occupancy", 0.0),
                "energy_before": metrics.get("energy_before", b_state.get("energy_consumption", 0.0)),
                "pmv_before": metrics.get("pmv_before", b_state.get("pmv", 0.0)),
                "energy_after": metrics.get("energy_after", 0.0),
                "pmv_after": metrics.get("pmv_after", 0.0),
                "temp_after": metrics.get("temp_after", 0.0),
                "energy_saving_pct": metrics.get("energy_saving_percent", 0.0),
                "execution_time_ms": metrics.get("execution_time_ms", 0.0),
                "simulation_time_ms": metrics.get("simulation_time_ms", 0.0),
                "rollback_status": metrics.get("rollback_status", "N/A"),
                "confidence": decision.get("confidence", 0.0),
                "reasoning": decision.get("reasoning", ""),
                "comfort_impact": decision.get("comfort_impact", "Low"),
                "estimated_saving_llm": decision.get("estimated_energy_saving", 0.0),
                "action_count": len(actions),
            }
            rows.append(row)

        return pd.DataFrame(rows)

    def get_latest_record(self) -> Optional[Dict[str, Any]]:
        """Returns the most recent cycle record."""
        records = self.get_raw_records()
        return records[-1] if records else None

    def get_previous_record(self) -> Optional[Dict[str, Any]]:
        """Returns the second most recent cycle record for comparisons."""
        records = self.get_raw_records()
        return records[-2] if len(records) >= 2 else None

    def get_cycle_summaries(self) -> List[CycleSummary]:
        """Converts raw records into strongly-typed CycleSummary objects."""
        df = self.get_audit_dataframe()
        if df.empty:
            return []

        summaries = []
        for _, row in df.iterrows():
            summaries.append(
                CycleSummary(
                    cycle=int(row["cycle"]),
                    timestamp=str(row["timestamp"]),
                    plan_id=str(row["plan_id"]),
                    model_name=str(row["model_name"]),
                    active_idf_version=str(row["active_idf_version"]),
                    energy_before=float(row["energy_before"]),
                    energy_after=float(row["energy_after"]),
                    energy_saving_pct=float(row["energy_saving_pct"]),
                    pmv_before=float(row["pmv_before"]),
                    pmv_after=float(row["pmv_after"]),
                    indoor_temp=float(row["indoor_temp"]),
                    outdoor_temp=float(row["outdoor_temp"]),
                    occupancy=float(row["occupancy"]),
                    humidity=float(row["humidity"]),
                    execution_time_ms=float(row["execution_time_ms"]),
                    simulation_time_ms=float(row["simulation_time_ms"]),
                    rollback_status=str(row["rollback_status"]),
                    confidence=float(row["confidence"]),
                    reasoning=str(row["reasoning"]),
                    comfort_impact=str(row["comfort_impact"]),
                    estimated_saving_llm=float(row["estimated_saving_llm"]),
                    action_count=int(row["action_count"]),
                )
            )
        return summaries
