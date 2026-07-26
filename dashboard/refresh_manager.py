"""Refresh Manager for Eco-Loop Streamlit Dashboard.

Manages automatic UI updates when the autonomous orchestrator updates audit_log.json.
"""

import time
from pathlib import Path
import streamlit as st


class RefreshManager:
    """Controls dashboard auto-refresh and file modification tracking."""

    @staticmethod
    def check_and_auto_refresh(audit_json_path: Path, interval_seconds: int = 3) -> None:
        """Checks if audit_log.json was updated and triggers Streamlit rerun.

        Args:
            audit_json_path: Path to audit_log.json.
            interval_seconds: Frequency to check for updates.
        """
        if not audit_json_path.exists():
            return

        current_mtime = audit_json_path.stat().st_mtime
        last_mtime = st.session_state.get("_last_audit_mtime", 0.0)

        if current_mtime > last_mtime:
            st.session_state["_last_audit_mtime"] = current_mtime
            # Trigger a rerun if this isn't the initial run
            if last_mtime > 0.0:
                st.rerun()
