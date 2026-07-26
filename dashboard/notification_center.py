"""Notification Center module for Eco-Loop Building Agents.

Generates real-time system event notifications for state changes,
rollbacks, validation warnings, and API status updates.
"""

from typing import Any, Dict, List, Optional
import pandas as pd
from dashboard.dashboard_models import Notification


class NotificationCenter:
    """Collects and processes real-time event notifications for the UI."""

    @staticmethod
    def generate_notifications(
        latest_record: Optional[Dict[str, Any]],
        df: pd.DataFrame,
        is_demo_mode: bool = False
    ) -> List[Notification]:
        """Analyzes audit history and returns ordered list of event notifications."""
        notifications: List[Notification] = []

        if is_demo_mode:
            notifications.append(
                Notification(
                    title="Demo Mode Active",
                    message="Running on offline demo dataset (demo_data.json).",
                    severity="warning",
                    timestamp="Live",
                )
            )

        if not latest_record:
            notifications.append(
                Notification(
                    title="System Idle",
                    message="Waiting for initial optimization cycle...",
                    severity="info",
                    timestamp="System",
                )
            )
            return notifications

        metrics = latest_record.get("metrics", {})
        decision = latest_record.get("llm_decision", {})
        ts = latest_record.get("timestamp", "Recent")

        # 1. Check Rollback
        if metrics.get("rollback_status") == "Successful":
            notifications.append(
                Notification(
                    title="Rollback Triggered",
                    message="Simulation error detected; automatically restored baseline parameters.",
                    severity="error",
                    timestamp=ts,
                )
            )

        # 2. Check Warnings / Validation Failures
        warnings = metrics.get("warnings", [])
        if warnings:
            for w in warnings:
                notifications.append(
                    Notification(
                        title="Validation Warning",
                        message=str(w),
                        severity="warning",
                        timestamp=ts,
                    )
                )

        # 3. New Decision Event
        actions_count = len(decision.get("actions", []))
        notifications.append(
            Notification(
                title="New Decision Generated",
                message=f"Llama 3.1 issued {actions_count} control action(s) (Confidence: {int(decision.get('confidence', 0.95)*100)}%).",
                severity="success",
                timestamp=ts,
            )
        )

        # 4. Simulation Completed
        sim_time = metrics.get("simulation_time_ms", 0.0)
        if sim_time > 0:
            notifications.append(
                Notification(
                    title="Simulation Completed",
                    message=f"EnergyPlus run finished in {sim_time/1000.0:.2f} s.",
                    severity="info",
                    timestamp=ts,
                )
            )

        return notifications
