"""Decision Audit Logger for Eco-Loop Building Agents.

Records every optimization cycle including timestamps, building state, LLM decisions,
execution plans, applied actions, and rich execution metrics. Saves to JSON/CSV.
"""

import csv
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from controller.models import ExecutionMetrics, ExecutionPlan
from llm.models import LLMDecision
from simulator.building_state import BuildingState
from simulator.paths import PathManager

logger = logging.getLogger(__name__)


class DecisionAuditLogger:
    """Logs complete optimization cycles into queryable audit trails."""

    def __init__(self, log_dir: Optional[Path] = None):
        if not log_dir:
            pm = PathManager.create()
            log_dir = pm.log_dir
            
        self.log_dir = Path(log_dir).resolve()
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.json_log_path = self.log_dir / "audit_log.json"
        self.csv_log_path = self.log_dir / "audit_log.csv"
        
        # Initialize CSV headers if missing
        if not self.csv_log_path.exists():
            self._init_csv_headers()

    def _init_csv_headers(self) -> None:
        with open(self.csv_log_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "timestamp", "plan_id", "model_name", "prompt_hash", "active_idf_version",
                "energy_before", "energy_after", "energy_saving_percent",
                "pmv_before", "pmv_after", "execution_time_ms", "rollback_status"
            ])

    def clear(self) -> None:
        """Clears all audit logs on system reset."""
        if self.json_log_path.exists():
            try:
                self.json_log_path.unlink()
            except Exception:
                pass
        self._init_csv_headers()

    def log_cycle(
        self,
        decision: LLMDecision,
        plan: ExecutionPlan,
        state: BuildingState,
        metrics: ExecutionMetrics,
        model_name: str = "llama-3.1-8b-instant",
        prompt_hash: str = "unknown",
        idf_version: str = "v001"
    ) -> None:
        """Records a full cycle to both JSON and CSV files."""
        timestamp = datetime.now().isoformat()
        
        record = {
            "timestamp": timestamp,
            "plan_id": plan.plan_id,
            "model_name": model_name,
            "prompt_hash": prompt_hash,
            "active_idf_version": idf_version,
            "building_state": state.to_dict(),
            "llm_decision": decision.to_dict(),
            "execution_plan": plan.to_dict(),
            "metrics": metrics.to_dict(),
        }
        
        self._append_json(record)
        self._append_csv(record)
        logger.info("AuditLogger: Successfully recorded cycle %s.", plan.plan_id)

    def _append_json(self, record: dict) -> None:
        records = []
        if self.json_log_path.exists():
            try:
                with open(self.json_log_path, "r", encoding="utf-8") as f:
                    records = json.load(f)
            except json.JSONDecodeError:
                pass
                
        records.append(record)
        
        with open(self.json_log_path, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2)

    def _append_csv(self, record: dict) -> None:
        m = record["metrics"]
        row = [
            record["timestamp"],
            record["plan_id"],
            record["model_name"],
            record["prompt_hash"],
            record["active_idf_version"],
            m.get("energy_before", 0.0),
            m.get("energy_after", 0.0),
            m.get("energy_saving_percent", 0.0),
            m.get("pmv_before", 0.0),
            m.get("pmv_after", 0.0),
            m.get("execution_time_ms", 0.0),
            m.get("rollback_status", "N/A"),
        ]
        
        with open(self.csv_log_path, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(row)
