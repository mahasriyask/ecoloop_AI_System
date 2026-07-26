"""Live Update Manager for Eco-Loop Dashboard.

Monitors audit log file modification timestamps and triggers Streamlit rerenders
only when new optimization cycles are detected. Replaces websocket_manager.
"""

import logging
import time
from pathlib import Path
from typing import Optional
import streamlit as st

from config import load_config

logger = logging.getLogger(__name__)


class LiveUpdateManager:
    """Manages intelligent live updates and lightweight polling for Streamlit."""

    def __init__(self, json_path: Optional[Path] = None):
        config = load_config()
        self.json_path = Path(json_path or (config.paths.logs_dir / "audit_log.json"))

    def check_for_updates(self, interval_sec: int = 3) -> bool:
        """Checks if audit log file was modified since last render.

        Returns:
            bool: True if an update was detected and a refresh occurred.
        """
        if "last_audit_mtime" not in st.session_state:
            st.session_state.last_audit_mtime = 0.0

        current_mtime = self.get_mtime()
        if current_mtime > st.session_state.last_audit_mtime:
            st.session_state.last_audit_mtime = current_mtime
            logger.info("New telemetry cycle detected in audit log. Triggering UI refresh.")
            return True

        return False

    def get_mtime(self) -> float:
        """Returns log file mtime."""
        if not self.json_path.exists():
            return 0.0
        try:
            return self.json_path.stat().st_mtime
        except OSError:
            return 0.0

    @staticmethod
    def setup_autorefresh(interval_ms: int = 4000, key: str = "eco_loop_refresh") -> None:
        """Attempts to use streamlit_autorefresh if installed, fallback gracefully."""
        try:
            from streamlit_autorefresh import st_autorefresh  # type: ignore
            st_autorefresh(interval=interval_ms, limit=None, key=key)
        except ImportError:
            # Fallback: Lightweight session state timestamp check
            pass
